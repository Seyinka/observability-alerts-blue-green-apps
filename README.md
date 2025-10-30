# Blue-Green Deployment with Nginx

This project demonstrates a Blue/Green deployment using Docker Compose and Nginx.

## How it works

- Blue and Green Node.js docker containers run simultaneously.
- Nginx sends all traffic to the **Blue App** by default.
- If the **Blue App** fails, Nginx runs the request on the **Green App** automatically.
- A Python script that monitors Nginx logs in real time and sends alerts to Slack for:
  - Failovers (Blue to Green)
  - High upstream 5xx error rates

## Prerequisites
- Cloud Server (AWS EC2 instance)
- Install Docker
- Install Docker compose
- Ensure you have your node.js app and docker image built on your machine
- A slack workspace with a channel and Incoming Webhook URL

## Getting Started

1. Clone the repo
```bash
git clone <repo>
```

2. Configure environment file
```bash
nano .env
# fill it with the environment vairbales required:

# SLACK_WEBHOOK_URL, ACTIVE_POOL, ERROR_RATE_THRESHOLD, WINDOW_SIZE, ALERT_COOLDOWN_SEC
```

3. Run the service
```bash
docker-compose up -d
```

1. Verify deployment
```bash
curl -I http://localhost:8080/version

# or

curl -I http://<instnace-ip>:8080/version
```

**Expected response sample**
```bash
HTTP/1.1 200 OK
Server: nginx/1.29.2
Date: Tue, 28 Oct 2025 22:25:51 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 48
Connection: keep-alive
X-Powered-By: Express
X-App-Pool: blue
X-Release-Id: v1.0.0
```

## Test Endpoints

Testing blue and green services individually:
```bash
# Blue direct
curl http://localhost:8081/version #or

curl http://<instance-ip>:8081/version

# Green direct
curl http://localhost:8082/version #or

curl http://<instance-ip>:8081/version

## Chaos Test and Automatic Failover
```bash
# Trigger chaos on Blue
curl -X POST "http://localhost:8081/chaos/start?mode=error"

# Test main endpoint (should show Green service)
curl -i http://localhost:8080/version
```
Failover message to slack:
![Failover](./images/failover-alert.png)

Error Rate message to slack after trigger:
![ErrorRate](./images/error%20rate.png)

## View Logs
Check NGINX container log:
```bash
docker exec -it nginx_proxy tail -n 10 /var/log/nginx/access.log #(use as example to view other conatiner logs)
```
After you run the above command, you'll see:
![containerLogs](./images/nginx-log.png)


## Verify Slack Alerts
- Check the channel linked to your slack_webhook_url for:
    - Failover detetcted messages
    - High error rate messages

## Troubleshooting
- When services won't start, run:
```bash
docker-compose logs
```
This command helps check for log errors.

Verify if `.env` file exixts
```bash
cat .env
```
Then, check if specified ports are already in use.
```bash
sudo lsof -i :8080
sudo lsof -i :8081
sudo lsof -i :8082
```

- When your container keeps restarting, run:
```bash
docker logs <conatiner-name> 
```
## Conclusion
This setup covers:

1. Setup instructions (`docker-compose up`, `.env` setup)  
2. Chaos testing / failover simulation steps  
3. Viewing logs and verifying Slack alerts  
4. Screenshots for submission proof  

---