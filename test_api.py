import requests

url = "http://127.0.0.1:5000/check_upi"
data = {"upi_id": "lottery123@upi"}

response = requests.post(url, json=data)
print(response.json())