#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║          DEMO_ORG Demo — Complete Attack Chain Runner                           ║
║          Self-contained script — no PurpleTeam Platform install needed      ║
╚══════════════════════════════════════════════════════════════════════════════╝

REQUIREMENTS (operator's laptop only):
    pip install paramiko pyyaml

FILES NEEDED (all 3 in the same folder):
    run_alpha_emulation.py              ← this script
    alfa_emulation_config.yaml           ← edit with your IPs / credentials
    alpha_emulation.txt             ← the step file (do not edit)

USAGE:
    # Preview commands without connecting to anything:
    python3 run_alpha_emulation.py --dry-run

    # Run the full scenario (pauses between phases — press ENTER to continue):
    python3 run_alpha_emulation.py

    # Run fully unattended (no pauses):
    python3 run_alpha_emulation.py --no-pause

    # Run specific phases only (numbers or ID substrings):
    python3 run_alpha_emulation.py --phases 1,2,3

    # Save a full output log:
    python3 run_alpha_emulation.py --log run_output.json
"""
from __future__ import annotations

import argparse
import html as _html
import json
import os
import pathlib
import re
import socket
import sys
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable

# ── Dependency checks ────────────────────────────────────────────────────────
try:
    import paramiko
except ImportError:
    print("\n[ERROR] paramiko is not installed.\n  Run: pip install paramiko\n")
    sys.exit(1)

try:
    import yaml
except ImportError:
    print("\n[ERROR] pyyaml is not installed.\n  Run: pip install pyyaml\n")
    sys.exit(1)

SCRIPT_DIR = pathlib.Path(__file__).parent.resolve()

# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  STEP PARSER                                                             ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@dataclass(frozen=True)
class Step:
    number: int
    label: str
    ttp: str | None
    commands: list[str]


def _substitute(text: str, placeholders: dict[str, str]) -> str:
    for k, v in placeholders.items():
        text = text.replace(f"<{k}>", v)
    return text


def parse_steps(path: pathlib.Path, placeholders: dict[str, str]) -> list[Step]:
    lines = path.read_text(encoding="utf-8").splitlines()
    has_directives = any(ln.lstrip().startswith("@step") for ln in lines)

    if not has_directives:
        steps: list[Step] = []
        for i, ln in enumerate(lines):
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            steps.append(Step(number=i + 1, label=ln, ttp=None,
                               commands=[_substitute(ln, placeholders)]))
        return steps

    steps = []
    cur_num: int | None = None
    cur_label = ""
    cur_ttp: str | None = None
    cur_cmds: list[str] = []
    auto_num = 0
    in_heredoc = False
    heredoc_end: str | None = None

    def flush():
        nonlocal cur_num, cur_label, cur_ttp, cur_cmds
        if cur_num is None or not cur_cmds:
            return
        steps.append(Step(number=cur_num, label=cur_label.strip(),
                           ttp=cur_ttp.strip() if cur_ttp else None,
                           commands=list(cur_cmds)))
        cur_cmds = []

    for ln in lines:
        if in_heredoc:
            raw = ln.rstrip()
            if raw.strip() == heredoc_end:
                in_heredoc = False
                heredoc_end = None
            if cur_num is not None:
                cur_cmds.append(_substitute(raw, placeholders))
            continue

        s = ln.strip()
        if not s or s.startswith("#"):
            continue

        if s.startswith("@step"):
            flush()
            m = re.match(r"^@step\s+(\d+)\s*(.*)$", s)
            if m:
                cur_num = int(m.group(1))
                cur_label = m.group(2).strip() or f"Step {cur_num}"
            else:
                m2 = re.match(r"^@step\s+(.*)$", s)
                if not m2:
                    continue
                auto_num += 1
                cur_num = auto_num
                cur_label = m2.group(1).strip() or f"Step {cur_num}"
            cur_ttp = None
            continue

        if s.startswith("@ttp"):
            m = re.match(r"^@ttp\s+(.*)$", s)
            cur_ttp = (m.group(1).strip() if m else "") or None
            continue

        if cur_num is None:
            continue

        cur_cmds.append(_substitute(s, placeholders))
        m_hd = re.search(r"<<[-\s]*['\"]?(\w+)['\"]?\s*$", s)
        if m_hd:
            in_heredoc = True
            heredoc_end = m_hd.group(1)

    flush()
    return steps


def parse_step_selector(selector: str, max_step: int = 9999) -> set[int]:
    def _i(s: str) -> int:
        s = s.strip().lower()
        if s in ("end", "last", "all"):
            return max_step
        try:
            return int(s)
        except ValueError:
            return max_step

    result: set[int] = set()
    for part in selector.split(","):
        p = part.strip()
        if not p:
            continue
        if "-" in p:
            a, b = p.split("-", 1)
            lo, hi = _i(a), _i(b)
            if hi < lo:
                lo, hi = hi, lo
            result.update(range(lo, hi + 1))
        else:
            result.add(_i(p))
    return result


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SSH RUNNER  (NX-OS interactive shell via paramiko)                      ║
# ╚══════════════════════════════════════════════════════════════════════════╝

@dataclass
class JumpHostCfg:
    host: str
    user: str
    password: str | None
    key: str | None


@dataclass
class RawResult:
    output: str
    exit_info: str
    duration_s: float
    output_html: str = ""

    def __post_init__(self):
        if not self.output_html:
            self.output_html = _html.escape(self.output)


def _is_exec_cmd(cmd: str) -> bool:
    c = cmd.strip().lower()
    return c.startswith((
        "show ", "copy ", "delete ", "clear ", "run ", "ssh ", "telnet ",
        "ethanalyzer ", "for ", "mkdir ", "echo ", "cp ", "/usr/", "/bin/",
        "/sbin/", "tcpdump ", "useradd ", "chpasswd", "chmod ", "chown ",
        "pkill ", "rm ", "guestshell ",
    )) or " | " in c or "&&" in c or ";" in c


def _is_config_cmd(cmd: str) -> bool:
    c = cmd.strip().lower()
    return c.startswith((
        "feature ", "username ", "interface ", "ip access-list ",
        "monitor session ", "tacacs-server ", "aaa ", "snmp-server ",
        "boot ", "tftp-server ", "no snmp-server ", "no tacacs-server ",
        "no monitor session ", "no interface ", "no username ", "no feature ",
    ))


def _auto_wrap_nxos_config(commands: list[str]) -> list[str]:
    """Insert conf t / end transitions automatically."""
    out: list[str] = []
    in_config = False
    for cmd in commands:
        c = cmd.strip()
        if not c:
            continue
        lo = c.lower()
        if lo in {"conf t", "configure terminal"}:
            if not in_config:
                out.append("conf t")
                in_config = True
            continue
        if lo == "end":
            if in_config:
                out.append("end")
                in_config = False
            continue
        if not in_config:
            if _is_config_cmd(c):
                out.append("conf t")
                in_config = True
            out.append(c)
        else:
            if _is_exec_cmd(c):
                out.append("end")
                in_config = False
            out.append(c)
    if in_config:
        out.append("end")
    return out


def _resolve_reachable(hostname: str, port: int, timeout: float = 3.0) -> str:
    try:
        results = socket.getaddrinfo(hostname, port, socket.AF_UNSPEC, socket.SOCK_STREAM)
    except Exception:
        return hostname
    for _, _, _, _, addr in results:
        ip = addr[0]
        try:
            with socket.create_connection((ip, port), timeout=timeout):
                return ip
        except Exception:
            continue
    return hostname


_NXOS_PROMPT     = re.compile(r"[\w\-]+(?:\([^)]*\))?[#>]\s*$", re.MULTILINE)
_PASSWORD_PROMPT = re.compile(r"(?i)(?:password:|'s password:|assword for [^\s]+:)\s*$")
_HOST_IN_PROMPT  = re.compile(r"@([\w.\-]+)")


class SSHRunner:
    def __init__(self, *, host, user, password, key, port,
                 connect_timeout, command_timeout, step_timeout,
                 auto_nxos_config_mode, auto_disable_paging,
                 strict_host_key, credentials, jump_host, sse_emit=None):
        self.host = host
        self.user = user
        self.password = password
        self.key = key
        self.port = port
        self.connect_timeout = connect_timeout
        self.command_timeout = command_timeout
        self.step_timeout = step_timeout
        self.auto_nxos_config_mode = auto_nxos_config_mode
        self.auto_disable_paging = auto_disable_paging
        self.strict_host_key = strict_host_key
        self.credentials = credentials
        self.jump_host = jump_host
        self.sse_emit = sse_emit
        self._kali: paramiko.SSHClient | None = None
        self._nexus: paramiko.SSHClient | None = None
        self._shell: paramiko.Channel | None = None

    def connect(self) -> None:
        policy = paramiko.RejectPolicy() if self.strict_host_key else paramiko.AutoAddPolicy()

        if self.jump_host:
            self._kali = paramiko.SSHClient()
            self._kali.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            kw: dict = dict(hostname=_resolve_reachable(self.jump_host.host, self.port),
                            username=self.jump_host.user or None, timeout=self.connect_timeout)
            if self.jump_host.key:
                kw.update(key_filename=os.path.expanduser(self.jump_host.key),
                          look_for_keys=False, allow_agent=False)
            elif self.jump_host.password:
                kw["password"] = self.jump_host.password
            try:
                self._kali.connect(**kw)
            except Exception as e:
                raise RuntimeError(f"Jump host {self.jump_host.host} unreachable: {e}") from e

            transport = self._kali.get_transport()
            assert transport is not None
            channel = transport.open_channel(
                "direct-tcpip", (self.host, self.port), (self.jump_host.host, self.port))

            self._nexus = paramiko.SSHClient()
            self._nexus.set_missing_host_key_policy(policy)
            nw: dict = dict(hostname=self.host, username=self.user,
                            timeout=self.connect_timeout, sock=channel)
            if self.key:
                nw.update(key_filename=os.path.expanduser(self.key),
                          look_for_keys=False, allow_agent=False)
            elif self.password:
                nw.update(password=self.password, look_for_keys=False, allow_agent=False)
            self._nexus.connect(**nw)
        else:
            self._nexus = paramiko.SSHClient()
            self._nexus.set_missing_host_key_policy(policy)
            nw = dict(hostname=self.host, username=self.user, timeout=self.connect_timeout)
            if self.key:
                nw.update(key_filename=os.path.expanduser(self.key),
                          look_for_keys=False, allow_agent=False)
            elif self.password:
                nw.update(password=self.password, look_for_keys=False, allow_agent=False)
            self._nexus.connect(**nw)

        self._shell = self._nexus.invoke_shell(width=200, height=50)
        self._shell.settimeout(0.2)
        self._drain_until_prompt(timeout=self.connect_timeout)

    def close(self) -> None:
        for obj in (self._shell, self._nexus, self._kali):
            try:
                if obj:
                    obj.close()
            except Exception:
                pass

    def run_step(self, step: Step) -> RawResult:
        assert self._shell is not None, "call connect() first"
        cmds = list(step.commands)
        if self.auto_nxos_config_mode:
            cmds = _auto_wrap_nxos_config(cmds)
        pre = ["terminal length 0"] if self.auto_disable_paging else []
        buf_parts: list[str] = []
        t0 = time.monotonic()
        for cmd in pre + cmds:
            out = self._send_command(cmd)
            buf_parts.append(out)
            self._emit_output(out)
            if time.monotonic() - t0 > self.step_timeout:
                buf_parts.append(f"\n[step_timeout] exceeded {self.step_timeout}s\n")
                break
        return RawResult(output="".join(buf_parts), exit_info="SSH",
                         duration_s=time.monotonic() - t0)

    def _send_command(self, cmd: str) -> str:
        assert self._shell is not None
        try:
            while self._shell.recv_ready():
                self._shell.recv(4096)
        except Exception:
            pass
        self._shell.send(cmd + "\n")
        time.sleep(0.15)
        return self._drain_until_prompt(timeout=self.command_timeout, cmd_echo=cmd[:30])

    def _drain_until_prompt(self, timeout: float, cmd_echo: str = "") -> str:
        assert self._shell is not None
        buf = ""
        deadline = time.monotonic() + timeout
        echo_seen = not cmd_echo
        while time.monotonic() < deadline:
            try:
                chunk = self._shell.recv(4096).decode("utf-8", errors="replace")
                buf += chunk
            except Exception:
                time.sleep(0.05)
                continue
            if _PASSWORD_PROMPT.search(buf):
                buf = self._handle_password_prompt(buf)
                echo_seen = True
                continue
            if not echo_seen and cmd_echo.lower() in buf.lower():
                echo_seen = True
            if echo_seen and _NXOS_PROMPT.search(buf):
                break
        return buf

    def _handle_password_prompt(self, buf: str) -> str:
        assert self._shell is not None
        m = _HOST_IN_PROMPT.search(buf)
        target = m.group(1) if m else ""
        cred = self.credentials.get(target, {})
        pw = cred.get("password", "")
        if not pw:
            print(f"\n[lateral-move] No credential for '{target}' — sending empty password")
        self._shell.send(pw + "\n")
        return ""

    def recover_shell_state(self) -> None:
        assert self._shell is not None
        try:
            self._shell.settimeout(0.3)
            for _ in range(30):
                try:
                    if not self._shell.recv_ready():
                        break
                    self._shell.recv(4096)
                except Exception:
                    break
            self._shell.settimeout(0.2)
            self._shell.send("\x03")
            time.sleep(0.2)
            self._shell.send("end\n")
            buf = self._drain_until_prompt(timeout=3)
            if _NXOS_PROMPT.search(buf):
                return
            self._shell.send("exit\n")
            self._drain_until_prompt(timeout=3)
        except Exception:
            pass

    def _emit_output(self, text: str) -> None:
        if self.sse_emit and text.strip():
            for line in text.splitlines():
                self.sse_emit({"type": "step_output", "line": line})


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  SCENARIO ENGINE                                                         ║
# ╚══════════════════════════════════════════════════════════════════════════╝

Emit = Callable[[dict], None]


def _is_runner_alive(runner) -> bool:
    try:
        if hasattr(runner, "_nexus") and runner._nexus:
            t = runner._nexus.get_transport()
            return t is not None and t.is_active()
    except Exception:
        pass
    return False


def _build_runner(target_cfg: dict, emit: Emit) -> SSHRunner:
    ssh_cfg = target_cfg.get("ssh", {})
    jh_dict = target_cfg.get("jump_host")
    jump_host = None
    if jh_dict and jh_dict.get("host"):
        jump_host = JumpHostCfg(
            host=jh_dict["host"],
            user=jh_dict.get("user", ""),
            password=jh_dict.get("password") or None,
            key=jh_dict.get("key") or None,
        )
    return SSHRunner(
        host=target_cfg.get("host", ""),
        user=target_cfg.get("user", ""),
        password=target_cfg.get("password") or None,
        key=target_cfg.get("key") or None,
        port=int(ssh_cfg.get("port", 22)),
        connect_timeout=int(ssh_cfg.get("connect_timeout", 15)),
        command_timeout=int(ssh_cfg.get("command_timeout", 30)),
        step_timeout=int(ssh_cfg.get("step_timeout", 120)),
        auto_nxos_config_mode=bool(ssh_cfg.get("auto_nxos_config_mode", True)),
        auto_disable_paging=bool(ssh_cfg.get("auto_disable_paging", True)),
        strict_host_key=bool(ssh_cfg.get("strict_host_key_checking", False)),
        credentials=target_cfg.get("credentials", {}),
        jump_host=jump_host,
        sse_emit=emit,
    )


def run_scenario(scenario: dict, emit: Emit, *,
                 phase_ids: list[str] | None = None,
                 pause_gate: threading.Event | None = None,
                 abort_event: threading.Event | None = None) -> dict:
    name      = scenario.get("name", "Scenario")
    variables = {str(k): str(v) for k, v in (scenario.get("variables") or {}).items()}
    phases    = list(scenario.get("phases") or [])
    targets   = dict(scenario.get("targets") or {})

    # Build shared credentials map for lateral-movement password injection
    all_creds: dict[str, dict] = {}
    for tcfg in targets.values():
        h = tcfg.get("host", "")
        if h:
            cred = {"user": tcfg.get("user", ""), "password": tcfg.get("password") or ""}
            all_creds[h] = cred
            try:
                ip = socket.gethostbyname(h)
                if ip != h:
                    all_creds[ip] = cred
            except Exception:
                pass
    # Inject credentials into every target config
    targets = {tid: {**tcfg, "credentials": all_creds} for tid, tcfg in targets.items()}

    if phase_ids:
        phases = [p for p in phases if p.get("id") in phase_ids]
    else:
        phases = [p for p in phases if not p.get("skip")]

    stats = dict(scenario=name, phases_total=len(phases),
                 phases_complete=0, phases_failed=0, phases_skipped=0,
                 steps_pass=0, steps_fail=0, steps_error=0, steps_skip=0,
                 start_time=time.time(), mitre_ttps=[])

    emit({"type": "run_start", "scenario": name, "phase_count": len(phases)})

    phase_results: dict[str, str] = {}
    runner_pool:   dict[str, Any] = {}

    for phase in phases:
        phase_id   = phase.get("id", "")
        phase_name = phase.get("name", phase_id)
        target_id  = phase.get("target", "")
        step_file  = phase.get("step_file", "")
        step_sel   = str(phase.get("steps", "all"))
        on_failure = phase.get("on_failure", "continue")
        dep        = phase.get("depends_on")
        deps       = dep if isinstance(dep, list) else ([dep] if dep else [])

        if deps and on_failure == "abort":
            failed = next((d for d in deps if phase_results.get(d) == "failed"), None)
            if failed:
                emit({"type": "phase_skip", "phase_id": phase_id,
                      "reason": f"dependency '{failed}' failed"})
                phase_results[phase_id] = "skipped"
                stats["phases_skipped"] += 1
                continue

        target_cfg = targets.get(target_id, {})
        emit({"type": "phase_start", "phase_id": phase_id, "phase_name": phase_name,
              "target": target_id, "target_host": target_cfg.get("host", ""),
              "ts": time.time()})

        if not step_file:
            emit({"type": "phase_result", "phase_id": phase_id, "status": "failed",
                  "error": "no step_file specified"})
            phase_results[phase_id] = "failed"; stats["phases_failed"] += 1; continue

        step_path = pathlib.Path(step_file)
        if not step_path.is_absolute():
            step_path = SCRIPT_DIR / step_file
        if not step_path.exists():
            emit({"type": "phase_result", "phase_id": phase_id, "status": "failed",
                  "error": f"step file not found: {step_file}"})
            phase_results[phase_id] = "failed"; stats["phases_failed"] += 1; continue

        all_steps = parse_steps(step_path, variables)
        max_step  = max((s.number for s in all_steps), default=9999)
        if step_sel.lower() in ("all", "*"):
            steps = all_steps
        else:
            sel   = parse_step_selector(step_sel, max_step=max_step)
            smap  = {s.number: s for s in all_steps}
            steps = [smap[n] for n in sorted(sel) if n in smap]

        if not steps:
            emit({"type": "phase_result", "phase_id": phase_id, "status": "complete",
                  "error": "no steps matched"})
            phase_results[phase_id] = "complete"; stats["phases_complete"] += 1; continue

        for s in steps:
            if s.ttp:
                ttp_id = s.ttp.split(" ")[0]
                if ttp_id not in stats["mitre_ttps"]:
                    stats["mitre_ttps"].append(ttp_id)

        emit({"type": "phase_steps_count", "phase_id": phase_id, "count": len(steps)})

        pool_key = f"{target_id}:ssh"
        runner = runner_pool.get(pool_key)
        if runner is not None and not _is_runner_alive(runner):
            try: runner.close()
            except Exception: pass
            runner = None
            runner_pool.pop(pool_key, None)

        if runner is None:
            try:
                runner = _build_runner(target_cfg, emit)
            except Exception as e:
                emit({"type": "phase_result", "phase_id": phase_id, "status": "failed",
                      "error": f"runner init failed: {e}"})
                phase_results[phase_id] = "failed"; stats["phases_failed"] += 1; continue
            try:
                runner.connect()
            except Exception as e:
                emit({"type": "phase_result", "phase_id": phase_id, "status": "failed",
                      "error": f"connection failed: {e}"})
                phase_results[phase_id] = "failed"; stats["phases_failed"] += 1; continue
            runner_pool[pool_key] = runner
        else:
            runner.recover_shell_state()

        phase_failed = False
        try:
            for idx, step in enumerate(steps):
                emit({"type": "step_start", "phase_id": phase_id,
                      "step": step.number, "label": step.label,
                      "ttp": step.ttp or "", "index": idx, "total": len(steps)})
                raw: RawResult | None = None
                status = "ERROR"
                try:
                    raw = runner.run_step(step)
                    status = "PASS"
                except Exception as e:
                    status = "ERROR"
                    phase_failed = True

                emit({"type": "step_result", "phase_id": phase_id,
                      "step": step.number, "label": step.label,
                      "ttp": step.ttp or "", "status": status,
                      "duration_s": round(raw.duration_s, 2) if raw else 0,
                      "output": (raw.output[-4000:] if raw else "")})

                key = f"steps_{status.lower()}"
                if key in stats: stats[key] += 1
                elif status in ("FAIL", "PARTIAL"): stats["steps_fail"] += 1

        finally:
            if phase_failed and pool_key in runner_pool:
                try: runner.close()
                except Exception: pass
                runner_pool.pop(pool_key, None)

        phase_status = "failed" if phase_failed else "complete"
        phase_results[phase_id] = phase_status
        if phase_status == "complete": stats["phases_complete"] += 1
        else:                          stats["phases_failed"]   += 1

        emit({"type": "phase_result", "phase_id": phase_id,
              "status": phase_status, "ts": time.time()})

        # Pause gate
        if (not phase_failed and phase.get("pause_after")
                and pause_gate is not None and abort_event is not None):
            emit({"type": "run_paused", "phase_id": phase_id,
                  "phase_name": phase_name, "timeout_s": 1800})
            pause_gate.clear()
            resumed = pause_gate.wait(timeout=1800)
            if not resumed or abort_event.is_set():
                for r in runner_pool.values():
                    try: r.close()
                    except Exception: pass
                emit({"type": "run_aborted",
                      "reason": "user_abort" if abort_event.is_set() else "pause_timeout"})
                stats["end_time"] = time.time()
                stats["duration_s"] = round(stats["end_time"] - stats["start_time"], 1)
                return stats
            emit({"type": "run_resumed", "phase_id": phase_id})

    stats["end_time"]   = time.time()
    stats["duration_s"] = round(stats["end_time"] - stats["start_time"], 1)
    for r in runner_pool.values():
        try: r.close()
        except Exception: pass
    emit({"type": "run_complete", "stats": stats})
    return stats


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  EMBEDDED SCENARIO  (targets / variables overridden by config file)      ║
# ╚══════════════════════════════════════════════════════════════════════════╝

# NOTE: host / user / password values here are PLACEHOLDERS.
#       They are fully replaced by alfa_emulation_config.yaml before execution.

_SCENARIO: dict = {
    "name": "DEMO_ORG Demo - Complete Attack Chain",
    "description": (
        "Full attack chain: SW1 recon, backdoor, lateral movement (SSH SW1→SW2), "
        "SW2 traffic capture, persistence, exfiltration, and cleanup."
    ),
    "phases": [
        {"id": "phase_1_sw1_recon",         "name": "Phase 1 / SW1 Reconnaissance",
         "on_failure": "abort",  "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "1-4",   "target": "SW1"},
        {"id": "phase_2_sw1_backdoor",       "name": "Phase 2 / SW1 Backdoor & Persistence",
         "depends_on": "phase_1_sw1_recon",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "5-7",   "target": "SW1"},
        {"id": "phase_3_lateral_sw2_recon",  "name": "Phase 3 / Lateral Movement + SW2 Recon",
         "depends_on": "phase_2_sw1_backdoor",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "8-11",  "target": "SW1"},
        {"id": "phase_4_sw2_capture",        "name": "Phase 4 / SW2 Collection & Setup",
         "depends_on": "phase_3_lateral_sw2_recon",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "12-18", "target": "SW1"},
        {"id": "phase_4b_persistence",       "name": "Phase 4b / SW2 Persistence",
         "depends_on": "phase_4_sw2_capture",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "19-25", "target": "SW1"},
        {"id": "phase_5_exfiltration",       "name": "Phase 5 / SW2 Exfiltration",
         "depends_on": "phase_4b_persistence",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "26-32", "target": "SW1"},
        {"id": "phase_6a_sw1_cleanup",       "name": "Phase 6a / SW1 Log Clear & Backdoor Removal",
         "depends_on": "phase_5_exfiltration",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "33-34", "target": "SW1"},
        {"id": "phase_6b_sw2_cleanup",       "name": "Phase 6b / SW2 Log Clear & Artifact Removal",
         "depends_on": "phase_6a_sw1_cleanup",
         "on_failure": "continue", "pause_after": True,
         "step_file": "alpha_emulation.txt", "steps": "35-38", "target": "SW2"},
    ],
    "targets": {
        "SW1": {"exec_method": "ssh", "host": "PLACEHOLDER", "user": "PLACEHOLDER",
                "password": "PLACEHOLDER", "type": "nxos"},
        "SW2": {"exec_method": "ssh", "host": "PLACEHOLDER", "user": "PLACEHOLDER",
                "password": "PLACEHOLDER", "type": "nxos"},
    },
    "variables": {},
}


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  TERMINAL OUTPUT                                                         ║
# ╚══════════════════════════════════════════════════════════════════════════╝

R="\033[0m"; BOLD="\033[1m"; DIM="\033[2m"
GREEN="\033[32m"; YELLOW="\033[33m"; RED="\033[31m"
CYAN="\033[36m"; BLUE="\033[34m"; PURPLE="\033[35m"; WHITE="\033[97m"
def _c(col, txt): return f"{col}{txt}{R}"


class TerminalEmitter:
    def __init__(self, log_file: pathlib.Path | None, no_pause: bool):
        self._log: list[dict] = []
        self._log_file = log_file
        self._no_pause = no_pause
        self._run_t = time.time()
        self._phase_t = time.time()
        self._lock = threading.Lock()
        self.pause_gate  = threading.Event()
        self.abort_event = threading.Event()

    def emit(self, ev: dict) -> None:
        with self._lock:
            self._log.append(ev)
        self._handle(ev)

    def _handle(self, ev: dict) -> None:
        t = ev.get("type", "")
        ts = datetime.now().strftime("%H:%M:%S")

        if t == "run_start":
            print()
            print(_c(BOLD+WHITE, "="*68))
            print(_c(BOLD+WHITE, f"  ⚡  {ev.get('scenario')}"))
            print(_c(BOLD+WHITE, "="*68))
            print()

        elif t == "phase_start":
            self._phase_t = time.time()
            print()
            print(_c(BOLD+BLUE, f"┌─ {ev.get('phase_name')}"))
            print(_c(DIM,       f"│  Target : {ev.get('target')} ({ev.get('target_host')})"))
            print(_c(DIM,       f"│  Time   : {ts}"))
            print(_c(BLUE,      "│"))

        elif t == "phase_skip":
            print(_c(YELLOW, f"  ⏭  Skipped — {ev.get('reason')}"))

        elif t == "step_start":
            ttp = f"  {_c(PURPLE, '[' + ev.get('ttp') + ']')}" if ev.get("ttp") else ""
            print(_c(CYAN, f"│  ▶ Step {ev.get('step')}: {ev.get('label')}") + ttp)

        elif t == "step_output":
            line = ev.get("line", "")
            if line.strip():
                print(_c(DIM, f"│    {line}"))

        elif t == "step_result":
            status = ev.get("status", "?")
            dur    = ev.get("duration_s", 0)
            col    = GREEN if status == "PASS" else (YELLOW if status == "SKIP" else RED)
            icon   = "✓" if status == "PASS" else ("⚠" if status == "SKIP" else "✗")
            print(_c(col, f"│    {icon} Step {ev.get('step')} — {status}  ({dur:.1f}s)"))
            if status not in ("PASS", "SKIP"):
                for ln in (ev.get("output") or "").splitlines()[-4:]:
                    if ln.strip():
                        print(_c(RED+DIM, f"│      {ln}"))

        elif t == "phase_result":
            elapsed = time.time() - self._phase_t
            st  = ev.get("status", "?")
            col = GREEN if st == "complete" else RED
            print(_c(BLUE, "│"))
            print(_c(col+BOLD, f"└─ Phase {'✓' if st=='complete' else '✗'} {st.upper()}  ({elapsed:.1f}s)"))

        elif t == "run_paused":
            if self._no_pause:
                self.pause_gate.set()
                return
            print()
            print(_c(YELLOW, f"  ⏸  Phase complete — press ENTER to continue to next phase "
                              f"(or Ctrl+C to abort)..."), end="", flush=True)
            try:
                input()
            except (EOFError, KeyboardInterrupt):
                print()
                self.abort_event.set()
            self.pause_gate.set()

        elif t == "run_aborted":
            print()
            print(_c(RED+BOLD, f"\n  ✗  Run ABORTED — {ev.get('reason', '')}"))

        elif t == "run_complete":
            elapsed = time.time() - self._run_t
            st = ev.get("stats", {})
            ok = st.get("phases_failed", 1) == 0
            print()
            print(_c(BOLD+WHITE, "="*68))
            print(_c((BOLD+GREEN) if ok else (BOLD+YELLOW), "  ✔  Run Complete"))
            print(_c(WHITE, f"     Elapsed  : {elapsed:.1f}s"))
            print(_c(WHITE, f"     Phases   : {st.get('phases_complete')} complete, "
                            f"{st.get('phases_failed')} failed, "
                            f"{st.get('phases_skipped')} skipped"))
            print(_c(WHITE, f"     Steps    : {st.get('steps_pass')} passed, "
                            f"{st.get('steps_error', 0) + st.get('steps_fail', 0)} failed"))
            if st.get("mitre_ttps"):
                print(_c(PURPLE, f"     TTPs     : {', '.join(st['mitre_ttps'])}"))
            print(_c(BOLD+WHITE, "="*68))
            print()
            if self._log_file:
                try:
                    self._log_file.write_text(
                        json.dumps(self._log, indent=2, default=str), encoding="utf-8")
                    print(_c(DIM, f"  Log saved → {self._log_file}"))
                except Exception as e:
                    print(_c(RED, f"  [WARN] Could not save log: {e}"))


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  DRY RUN                                                                 ║
# ╚══════════════════════════════════════════════════════════════════════════╝

def dry_run(scenario: dict) -> None:
    phases    = scenario.get("phases") or []
    variables = {str(k): str(v) for k, v in (scenario.get("variables") or {}).items()}
    print(_c(BOLD+WHITE, "="*68))
    print(_c(BOLD+YELLOW, "  DRY RUN — no SSH connections will be opened"))
    print(_c(BOLD+WHITE, "="*68))
    for phase in phases:
        name      = phase.get("name", phase.get("id"))
        step_file = phase.get("step_file", "")
        step_sel  = phase.get("steps")
        target    = phase.get("target", "")
        path      = pathlib.Path(step_file)
        if not path.is_absolute():
            path = SCRIPT_DIR / step_file
        print()
        print(_c(BOLD+BLUE, f"┌─ {name}  [{target}]"))
        print(_c(DIM,       f"│  {step_file}  steps: {step_sel or 'all'}"))
        if not path.exists():
            print(_c(RED, f"│  [ERROR] Step file not found: {path}"))
            print(_c(BLUE, "└─"))
            continue
        all_steps = parse_steps(path, variables)
        max_step  = max((s.number for s in all_steps), default=9999)
        if step_sel:
            sel   = parse_step_selector(str(step_sel), max_step)
            smap  = {s.number: s for s in all_steps}
            steps = [smap[n] for n in sorted(sel) if n in smap]
        else:
            steps = all_steps
        for s in steps:
            ttp = f"  {_c(PURPLE, '[' + s.ttp + ']')}" if s.ttp else ""
            print(_c(CYAN, f"│  ▶ Step {s.number}: {s.label}") + ttp)
            for cmd in s.commands:
                print(_c(DIM, f"│      {cmd}"))
        print(_c(BLUE, "└─"))
    print()


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  CONFIG LOADER + MERGER                                                  ║
# ╚══════════════════════════════════════════════════════════════════════════╝

def load_config(path: pathlib.Path) -> dict:
    if not path.exists():
        print(_c(RED, f"\n[ERROR] Config file not found: {path}"))
        print(_c(DIM,  "  Copy alfa_emulation_config.yaml next to this script and edit it.\n"))
        sys.exit(1)
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        print(_c(RED, f"\n[ERROR] YAML parse error in {path}:\n  {e}\n"))
        sys.exit(1)


def apply_config(scenario: dict, cfg: dict) -> dict:
    """Overlay config file values onto the embedded scenario."""
    import copy
    s = copy.deepcopy(scenario)

    # Override targets
    for name, tcfg in (cfg.get("targets") or {}).items():
        s["targets"].setdefault(name, {}).update(tcfg)

    # Apply SSH settings to every target
    ssh = cfg.get("ssh") or {}
    if ssh:
        for t in s["targets"].values():
            t.setdefault("ssh", {}).update(ssh)

    # Merge variables (config wins)
    s_vars = dict(s.get("variables") or {})
    s_vars.update(cfg.get("variables") or {})
    s["variables"] = s_vars

    return s


def check_unresolved(scenario: dict) -> list[str]:
    """Return any <PLACEHOLDER> variables still unresolved after config merge."""
    import json as _j
    text = _j.dumps(scenario)
    return list(set(re.findall(r"<[A-Za-z0-9_]+>", text)))


def filter_phases(phases: list[dict], spec: str) -> list[str] | None:
    if not spec:
        return None
    result: list[str] = []
    for tok in (t.strip() for t in spec.split(",")):
        if tok.isdigit():
            idx = int(tok) - 1
            if 0 <= idx < len(phases):
                result.append(phases[idx]["id"])
            else:
                print(_c(YELLOW, f"  [WARN] Phase index {tok} out of range"))
        else:
            matches = [p["id"] for p in phases if tok.lower() in p["id"].lower()
                       or tok.lower() in p.get("name", "").lower()]
            if matches:
                result.extend(matches)
            else:
                print(_c(YELLOW, f"  [WARN] No phase matching '{tok}'"))
    return result or None


# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  MAIN                                                                    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

def main() -> None:
    ap = argparse.ArgumentParser(
        description="DEMO_ORG Demo — Complete Attack Chain Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--config",   "-c", default="alfa_emulation_config.yaml",
                    help="Config YAML with IPs/credentials (default: alfa_emulation_config.yaml)")
    ap.add_argument("--steps",    "-s", default="alpha_emulation.txt",
                    help="Step file path (default: alpha_emulation.txt)")
    ap.add_argument("--phases",   "-p", default="",
                    help="Phases to run — numbers (1,2,3) or ID substrings (recon,exfil)")
    ap.add_argument("--dry-run",  "-n", action="store_true",
                    help="Print all commands — no SSH connections")
    ap.add_argument("--no-pause",       action="store_true",
                    help="Skip between-phase pauses (fully unattended)")
    ap.add_argument("--log",      "-l", default="",
                    help="Save event log to JSON file (e.g. --log run_output.json)")
    args = ap.parse_args()

    cfg_path   = pathlib.Path(args.config)
    steps_path = pathlib.Path(args.steps)
    if not steps_path.is_absolute():
        steps_path = SCRIPT_DIR / steps_path

    # Resolve config relative to script dir if not absolute
    if not cfg_path.is_absolute():
        cfg_path = SCRIPT_DIR / cfg_path

    print(_c(DIM, f"\n  Config    : {cfg_path}"))
    print(_c(DIM, f"  Step file : {steps_path}"))

    cfg      = load_config(cfg_path)
    scenario = apply_config(_SCENARIO, cfg)

    # Patch all phases to use the resolved step file path
    for phase in scenario["phases"]:
        phase["step_file"] = str(steps_path)

    # Check for unresolved placeholders
    unresolved = check_unresolved(scenario)
    if unresolved:
        print(_c(YELLOW, f"\n  [WARN] Unresolved placeholders in config: {unresolved}"))
        print(_c(DIM,    "  Add them to the 'variables:' section of alfa_emulation_config.yaml\n"))

    if args.dry_run:
        dry_run(scenario)
        return

    # Validate step file exists
    if not steps_path.exists():
        print(_c(RED, f"\n[ERROR] Step file not found: {steps_path}"))
        print(_c(DIM,  "  Place alpha_emulation.txt next to this script.\n"))
        sys.exit(1)

    log_path = pathlib.Path(args.log) if args.log else None
    emitter  = TerminalEmitter(log_file=log_path, no_pause=args.no_pause)
    phase_ids = filter_phases(scenario.get("phases", []), args.phases)
    if phase_ids:
        print(_c(DIM, f"  Phases    : {', '.join(phase_ids)}"))

    try:
        run_scenario(
            scenario, emitter.emit,
            phase_ids=phase_ids,
            pause_gate=emitter.pause_gate,
            abort_event=emitter.abort_event,
        )
    except KeyboardInterrupt:
        print()
        print(_c(YELLOW, "\n  Interrupted — aborting."))
        emitter.abort_event.set()
        emitter.pause_gate.set()
        sys.exit(130)
    except Exception as e:
        print(_c(RED, f"\n[ERROR] {e}"))
        import traceback; traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
