# This script connects to Splunk, runs a search, and visualizes results
import pandas as pd
import matplotlib.pyplot as plt
from splunklib.client import Service
from splunklib.results import JSONResultsReader

def main():
    # Splunk connection details
    splunk_host = "10.90.15.230"
    splunk_port = 8089
    splunk_token = "eyJraWQiOiJzcGx1bmsuc2VjcmV0IiwiYWxnIjoiSFM1MTIiLCJ2ZXIiOiJ2MiIsInR0eXAiOiJzdGF0aWMifQ.eyJpc3MiOiJ0bWUgZnJvbSBhdGwtdG1lLXNwbHVuay11YnVudHUyNC1zZXJ2ZXIiLCJzdWIiOiJ0bWUiLCJhdWQiOiJHaXRIdWJBY2Nlc3MiLCJpZHAiOiJTcGx1bmsiLCJqdGkiOiIwMTRiZDBhYjA5NjljZjc1ZmY1MTAyZjExZWFhN2JkZDZhMTVjODM2YzAxNzIwYjJlMmQ3ZDRhNDRhZDE5YTgwIiwiaWF0IjoxNzY5MDM2NDUyLCJleHAiOjE3OTk0NDkyNTIsIm5iciI6MTc2OTAzNjUxMn0.uLY6vKNZc3LHtvfo-KQ3JHKIb1ADncaO0gkU_AgQ2Cjg3BE_52DyfahdaxBZdMyk-tseN4vVbmNAw0Hc5X3Spg"

    # Connect to Splunk using token
    service = Service(
        host=splunk_host,
        port=splunk_port,
        scheme="https",
        token=splunk_token,
        verify=False  # Disable SSL certificate validation
    )

    # Search query
    search_query = (
        'search index=CML sourcetype="cisco:ios" earliest=-7d@d latest=now '
        '| stats count as message_count by host, _time, message_text '
        '| appendpipe [ stats count as total_message_count by host | eval _time="" | eval message_text="" ]'
    )

    # Run the search
    import time
    job = service.jobs.create(search_query, exec_mode="normal")
    timeout = 60  # seconds
    poll_interval = 2
    waited = 0
    while not job.is_done() and waited < timeout:
        time.sleep(poll_interval)
        waited += poll_interval
        job.refresh()
    if not job.is_done():
        print("Search job did not complete in time.")
        return

    # Get results
    import io
    results = job.results(output_mode="json")
    raw = results.read()
    print("\n--- RAW SPLUNK RESULTS ---\n")
    print(raw[:2000])  # Print first 2000 chars for debug
    print("\n--- END RAW SPLUNK RESULTS ---\n")
    results_buffer = io.BytesIO(raw)
    data = []
    for result in JSONResultsReader(results_buffer):
        if isinstance(result, dict):
            data.append({
                'date': result.get('_time'),
                'host': result.get('host'),
                'message_text': result.get('message_text')
            })

    if not data:
        print("No results found.")
        return

    df = pd.DataFrame(data)
    print(df.head())

    # Total message count per host
    host_counts = df.groupby('host').size().reset_index(name='message_count')
    print("\nTotal message count per host:")
    print(host_counts)

    # Visualization: count of messages per host over time
    df['date'] = pd.to_datetime(df['date'])
    pivot = df.pivot_table(index='date', columns='host', values='message_text', aggfunc='count', fill_value=0)
    pivot.plot(figsize=(12,6))
    plt.title('Count of Messages per Host Over Time')
    plt.ylabel('Message Count')
    plt.xlabel('Date')
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
import sys
from pptx import Presentation

def extract_text_from_pptx(pptx_path, output_txt_path):
    prs = Presentation(pptx_path)
    all_text = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text.strip()
                if text:
                    all_text.append(text)
    with open(output_txt_path, "w", encoding="utf-8") as f:
        for item in all_text:
            f.write(item + "\n\n")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python extract_pptx_text.py <input_pptx> <output_txt>")
        sys.exit(1)
    extract_text_from_pptx(sys.argv[1], sys.argv[2])
    print(f"Extracted text saved to {sys.argv[2]}")
