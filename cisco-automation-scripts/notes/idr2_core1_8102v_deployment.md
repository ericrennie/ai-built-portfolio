# Deploying CML 8102v (idr-2-core-1) Alongside Physical 8000 (idr-2-core-0)

**Goal:** Insert a CML 8102v IOS-XR router in-line for the **Client/Attacker VLAN** (10.0.112.16/28), with OSPF area 0 between the two XR routers. All other VLAN gateways remain on `idr-2-core-0`.

---

## 1. IP Plan

| Resource | Value |
|---|---|
| New device hostname | `idr-2-core-1` |
| Mgmt IP (Mgmt VLAN, 10.0.112.64/27) | **10.0.112.86** (verify free) |
| Mgmt default GW | 10.0.112.65 |
| Loopback0 (router-id) | **10.255.0.1/32** |
| L3 P2P link to `idr-2-core-0` | **10.0.113.224/30** (`.225` core-0, `.226` core-1) |
| Client/Attacker VLAN ID | **VLAN 112** (assumed; adjust to your trunk) |
| Client/Attacker subnet | 10.0.112.16/28 |
| Client/Attacker GW (moves to core-1) | **10.0.112.17** |
| OSPF process | `100`, area `0` |
| DNS / NTP | 10.0.0.10 / ntp.example.com |

> **Note:** The link `10.0.113.224/30` is illustrative — pick any free /30 in your 10.0.113.0/24 range. Confirm against your existing 113.x assignments shown on the diagram.

---

## 2. Physical / Logical Cabling

```
   +------------------+        L3 P2P /30        +------------------+
   |  Phys 8000 XR    |  GigE0/0/0/5  ◄─────────►|  CML 8102v XR    |
   |  idr-2-core-0    |  10.0.113.225  10.0.113.226|  idr-2-core-1    |
   |                  |                            |                  |
   |  Trunk to swt    |                            |  Trunk to swt    |
   |  (no longer      |                            |  (carries VLAN   |
   |   carries V112)  |                            |   112 only)      |
   +--------┬---------+                            +---------┬--------+
            │                                                │
            │              tapMgmt Switch                    │
            └────────────────────┬───────────────────────────┘
                                 │
                       Client/Attacker VLAN 112
                          10.0.112.16/28
```

- Add one new physical/virtual link between core-0 and core-1 (the /30 P2P).
- On the tapMgmt switch: keep the trunk to core-0 but **remove VLAN 112** from its allowed list. Add a new trunk to core-1 carrying **VLAN 112** (and a tag for the P2P if you prefer to run it over the same trunk).

---

## 3. Config — `idr-2-core-1` (NEW CML 8102v)

```cfg
hostname idr-2-core-1
!
domain name example.com
domain name-server 10.0.0.10
!
clock timezone UTC
ntp
 server 10.0.8.100
!
! ── Mgmt ──────────────────────────────────────────────
interface MgmtEth0/RP0/CPU0/0
 description Mgmt VLAN
 ipv4 address 10.0.112.86 255.255.255.224
 no shutdown
!
router static
 address-family ipv4 unicast
  ! Default for OOB mgmt only — separate VRF recommended in prod
  0.0.0.0/0 10.0.112.65
!
! ── Loopback (Router-ID) ──────────────────────────────
interface Loopback0
 description Router-ID
 ipv4 address 10.255.0.1 255.255.255.255
!
! ── P2P link to idr-2-core-0 ──────────────────────────
interface GigabitEthernet0/0/0/0
 description P2P to idr-2-core-0
 ipv4 address 10.0.113.226 255.255.255.252
 no shutdown
!
! ── Client/Attacker VLAN gateway (sub-int on trunk) ───
interface GigabitEthernet0/0/0/1
 description Trunk to tapMgmt switch
 no shutdown
!
interface GigabitEthernet0/0/0/1.112
 description Client/Attacker VLAN 112 GW (10.0.112.16/28)
 encapsulation dot1q 112
 ipv4 address 10.0.112.17 255.255.255.240
 no shutdown
!
! ── OSPF to physical 8000 ─────────────────────────────
router ospf 100
 router-id 10.255.0.1
 area 0
  interface Loopback0
   passive enable
  !
  interface GigabitEthernet0/0/0/0
   network point-to-point
   cost 10
  !
  interface GigabitEthernet0/0/0/1.112
   passive enable
  !
 !
!
! ── SSH ───────────────────────────────────────────────
ssh server v2
ssh server vrf default
!
end
```

---

## 4. Config Changes — `idr-2-core-0` (PHYSICAL 8000, additive only)

> Only **two** changes: add the P2P interface + OSPF, and **remove** the VLAN 112 SVI you currently host as the Client/Attacker GW.

```cfg
! ── ADD: P2P link to idr-2-core-1 ─────────────────────
interface GigabitEthernet0/0/0/5
 description P2P to idr-2-core-1
 ipv4 address 10.0.113.225 255.255.255.252
 no shutdown
!
! ── ADD: OSPF (or merge into existing process) ────────
router ospf 100
 router-id <existing-loopback-or-pick-one e.g. 10.255.0.0>
 area 0
  interface Loopback0
   passive enable
  !
  interface GigabitEthernet0/0/0/5
   network point-to-point
   cost 10
  !
  ! Redistribute connected for other VLAN subnets so core-1
  ! (and anything behind it) can reach DMZ/Server/Wireless:
 !
 redistribute connected
!
! ── REMOVE: existing Client/Attacker VLAN 112 SVI ─────
no interface GigabitEthernet0/0/0/X.112
!   (or whichever sub-int hosts 10.0.112.17 today —
!    check `show running-config | inc 10.0.112.17`)
!
! ── (Switch side) remove VLAN 112 from this trunk's
!     allowed list so STP/MAC learning stays clean.
end
```

---

## 5. Verification

On `idr-2-core-1`:
```
show ipv4 interface brief
show ospf neighbor          ! expect FULL with idr-2-core-0
show route ospf             ! should learn 10.0.112.0/28, .32/28, .48/28, etc.
ping 10.0.113.225
ping 10.0.112.65            ! (Mgmt GW via core-0)
```

From a Client/Attacker host (e.g. `plum-win11` 10.0.112.18):
```
ping 10.0.112.17            ! new default GW (core-1)
tracert 10.0.112.34         ! should show: 10.0.112.17 → 10.0.113.225 → dest
tracert 8.8.8.8             ! should egress via core-0 → labgw
```

---

## 6. Telemetry / SNA Visibility Bonus

Because *all* Client/Attacker VLAN traffic now hairpins through core-1, you get a clean place to:

- Enable **NetFlow v9 / IPFIX** export on `Gi0/0/0/1.112` and `Gi0/0/0/0` to your Flow Collector `10.0.112.69` (`sna-fcnf-0`).
- Mirror flows to **Cisco Telemetry Broker** `10.0.112.74` (`idr-2-ctb-0`) for fan-out.
- Compare detection fidelity before/after, since core-1 sees the un-NAT'd intra-lab traffic.

```cfg
flow exporter-map SNA-FC
 version v9
 destination 10.0.112.69
 transport udp 2055
 source MgmtEth0/RP0/CPU0/0
!
flow monitor-map SNA-MON
 record ipv4
 exporter SNA-FC
 cache entries 65535
!
interface GigabitEthernet0/0/0/1.112
 flow ipv4 monitor SNA-MON ingress
 flow ipv4 monitor SNA-MON egress
!
```

---

## 7. Rollback (1 minute)

1. On `idr-2-core-0`: re-add the VLAN 112 SVI with IP `10.0.112.17/28`.
2. On the tapMgmt switch: re-add VLAN 112 to the core-0 trunk; remove from core-1 trunk.
3. Shut `Gi0/0/0/1.112` on core-1.

Done — clients resolve ARP back to the physical 8000.
```

Saved to [idr2_core1_8102v_deployment.md](idr2_core1_8102v_deployment.md). Highlights:

- **One new P2P /30** between the two XR routers (`10.0.113.224/30`)
- **OSPF area 0** between them — full-mesh routing, no static routes needed
- **Only the Client/Attacker VLAN gateway moves** to the new 8102v — rest of lab untouched
- **NetFlow export** snippet ready so SNA picks up the new vantage point
- **One-minute rollback** if anything goes sideways

Confirm your free /30 in the 10.0.113.x range and the VLAN ID currently used for the Client/Attacker subnet, then we can lab the configs.