# Scheduled report execution and delivery

AgencyGrid executes due schedules through the authenticated job endpoint:

`POST /jobs/run-due`

The endpoint requires the `X-Job-Token` header. Set a long, random `JOB_RUNNER_TOKEN` in the backend environment and configure an external cron/uptime scheduler to call this endpoint every 1–5 minutes. Keep the token in the scheduler's secret store; never put it in frontend code or a public URL.

Example request:

```bash
curl -X POST "$AGENCYGRID_BACKEND_URL/jobs/run-due" \
  -H "X-Job-Token: $JOB_RUNNER_TOKEN"
```

The runner executes due reports, advances the schedule, records successful or failed report runs, and creates in-app notifications for business owners and admins. Missed occurrences are coalesced into one catch-up run rather than producing a burst.

## Webhook delivery

To deliver completed report data to an external system, create an AgencyGrid outbound webhook endpoint for the business and subscribe it to `report.completed`. AgencyGrid sends a signed HTTPS POST containing the report ID, title, report type, status, creation time, and generated result. Verify `X-Webhook-Timestamp` and `X-Webhook-Signature` using the endpoint secret before processing the payload. Delivery attempts and failures are tracked; endpoints are automatically disabled after repeated failures.

Only active endpoints subscribed to `report.completed` receive report events. A successful report remains saved even if webhook delivery fails. Configure external email automation (for example, through your own webhook receiver) if email delivery is required; direct SMTP/email delivery is not included in this phase.
