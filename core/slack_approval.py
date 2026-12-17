"""Slack approval message: amount, customer, ticket, reason, reduced-amount."""
import json, urllib.request
def approval_payload(amount, customer, ticket_url, reason, approval_id):
    return {"text": f"Refund approval needed: ${amount} for {customer}",
      "blocks":[{"type":"section","text":{"type":"mrkdwn",
        "text":f"*Refund ${amount}* — {customer}\nReason: {reason}\nTicket: {ticket_url}\nApproval: {approval_id}"}},
       {"type":"actions","elements":[
        {"type":"button","text":{"type":"plain_text","text":"Approve"},"value":approval_id},
        {"type":"button","text":{"type":"plain_text","text":"Approve reduced"},"value":approval_id+":reduced"},
        {"type":"button","text":{"type":"plain_text","text":"Reject"},"value":approval_id+":reject"}]}]}
def send(webhook_url, payload):
    req=urllib.request.Request(webhook_url,data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=10) as r: return r.status
