
from datetime import datetime, timedelta
import os, json, time, requests, argparse

GITHUB_SEARCH_URL = "https://api.github.com/search/repositories"
HEADERS = {"Accept": "application/vnd.github+json", "Authorization": ""}

def get_argparser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='optional arguments')
    parser.add_argument('--fetch_last_years', type=int, default=5, help='Number of years to fetch repositories from (default: 5)')
    parser.add_argument('--output_directory', type=str, default='out_requests', help='Directory to save the output files ')

    required = parser.add_argument_group('required arguments')
    required.add_argument('--token', type=str, required=True, help='GitHub API token')
    required.add_argument('--language', type=str, required=True, help='Programming language to search for')
    return parser


def check_rate_limit() -> bool:
    """Check GitHub API rate limit and wait, if necessary"""
    response = requests.get("https://api.github.com/rate_limit", headers=HEADERS)
    if response.status_code == 200:
        data = response.json()
        remaining = data["resources"]["search"]["remaining"]
        reset_time = data["resources"]["search"]["reset"]
        
        if remaining <= 5:  
            wait_time = reset_time - int(time.time()) + 10 
            if wait_time > 0:
                print(f"Rate limit almost reached. Waiting for {wait_time} seconds...")
                time.sleep(wait_time)
                return True
    return False


def fetch_repositories_by_date(language, start_date, end_date, granularity="day"):
    check_rate_limit()

    query = f"language:{language} created:{start_date}..{end_date}"
    params = {"q": query, "per_page": 1, "page": 1}

    start_dt, end_dt = datetime.fromisoformat(start_date), datetime.fromisoformat(end_date)
    
    try:
        response = requests.get(GITHUB_SEARCH_URL, headers=HEADERS, params=params)
        response.raise_for_status()
        data = response.json()

        total_count = data.get("total_count", 0)
        print(f"Checking range {start_date} to {end_date}: total_count = {total_count}")
    
        if total_count > 1000:
            if granularity == "month" and (end_dt - start_dt).days > 1:
                print(f"Range {start_date} to {end_date} exceeds limit; switching to day granularity")
                return fetch_by_sliding_window(language, start_date, end_date, "day")
                
            elif granularity == "day" and (end_dt - start_dt).seconds > 3600:
                print(f"Range {start_date} to {end_date} exceeds limit; switching to hour granularity")
                return fetch_by_sliding_window(language, start_date, end_date, "hour")
                
            elif granularity == "hour":
                print(f"Hourly granularity for {start_date} to {end_date} exceeds GitHub's limits. Attempt to retrieve the first 1000 results...")
    
        all_repositories = list()
        params["per_page"] = 100  
        page = 1
        
        while True:
            check_rate_limit()  
            params["page"] = page
            response = requests.get(GITHUB_SEARCH_URL, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "items" in data:
                items = data["items"]
                all_repositories.extend(items)
                if len(items) < 100 or len(all_repositories) >= 1000:
                    break
                page += 1
            else:
                print(f"Error or no items returned: {data}")
                break
        
        return all_repositories
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching repositories: {e}\n\nWaiting for 10 seconds...")
        time.sleep(10) 
        return list()


def fetch_by_sliding_window(language, start_date, end_date, granularity="month"):
    all_repositories = list()
    start_dt, end_dt = datetime.fromisoformat(start_date), datetime.fromisoformat(end_date)
    
    current_dt = start_dt
    if granularity == "month":
        increment = timedelta(days=30)
    elif granularity == "day":
        increment = timedelta(days=1)
    elif granularity == "hour":
        increment = timedelta(hours=1)
    else:
        increment = timedelta(days=30)
    
    while current_dt < end_dt:
        next_dt = min(current_dt + increment, end_dt)
        current_date_str = current_dt.strftime("%Y-%m-%d") if granularity != "hour" else current_dt.strftime("%Y-%m-%dT%H:%M:%S")
        next_date_str = next_dt.strftime("%Y-%m-%d") if granularity != "hour" else next_dt.strftime("%Y-%m-%dT%H:%M:%S")
        
        print(f"Fetching repos created between {current_date_str} and {next_date_str} ...")
        repositories = fetch_repositories_by_date(language, current_date_str, next_date_str, granularity)
        print(f"  --> Found {len(repositories)} repositories.")
        all_repositories.extend(repositories)
        current_dt = next_dt
    
    return all_repositories


def fetch_repositories(language, years_back=10):
    today = datetime.today()
    start_date = today - timedelta(days=365 * years_back)
    start_date_str, end_date_str = start_date.strftime("%Y-%m-%d"), today.strftime("%Y-%m-%d")
    
    print(f"Fetching {language} repositories from {start_date_str} to {end_date_str}")
    return fetch_by_sliding_window(language, start_date_str, end_date_str, "month")
    
if __name__ == '__main__':
    parser = get_argparser()
    args = parser.parse_args()

    HEADERS["Authorization"] = f"Bearer {args.token}"
    repositories = fetch_repositories(args.language, years_back=args.fetch_last_years)

    os.makedirs(args.output_directory, exist_ok=True)
    output_directory = f"{args.output_directory}/{args.language.lower()}_github_requests.json"
    with open(output_directory, "w") as f:
        json.dump(repositories, f)

    print(f"Fetched {len(repositories)} repositories in total")