import requests

def describe(status_code):
    descriptions = {
        200: "OK — Request succeeded",
        201: "Created — New resource created successfully",
        204: "No Content — Success, but nothing to return",
        301: "Moved Permanently — Resource has a new URL",
        400: "Bad Request — Your request has an error",
        401: "Unauthorized — Authentication required",
        403: "Forbidden — You don't have permission",
        404: "Not Found — Resource doesn't exist",
        405: "Method Not Allowed — Wrong HTTP method for this resource",
        422: "Unprocessable Entity — Data validation failed",
        429: "Too Many Requests — Rate limit exceeded",
        500: "Internal Server Error — Server broke",
        502: "Bad Gateway — Upstream server error",
        503: "Service Unavailable — Server is down",
    }
    return descriptions.get(status_code, "See HTTP status codes documentation.")

def categorize(status_code):
    category = status_code // 100
    category_desc = {
        1: "Informational",
        2: "Success",
        3: "Redirection",
        4: "Client Error",
        5: "Server Error"  
    }
    return category_desc.get(category, "See HTTP status code documentation.")

def safe_api_call(method, path):
    BASE_URL = "https://jsonplaceholder.typicode.com"
    url = BASE_URL + path
    response = requests.request(method, url)
    
    return (
        f"{method.upper()} {path}\n"
        f"  Status: {response.status_code}, Category: ({categorize(response.status_code)})\n"
        f"  Description: {describe(response.status_code)}\n"
    )

operations = [
    ("GET", "/posts/1"),
    ("GET", "/posts/99999"),
    ("POST", "/posts"),
    ("DELETE", "/posts/1"),
    ("GET", "/invalidendpoint"),
    ("GET", "/users/1/todos"),
]

for method, path in operations:
    print(safe_api_call(method, path))