from flask import Flask, request, jsonify
import socket
import ssl
import dns.resolver
import requests
import os

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "status": "Active",
        "message": "Mail Info API is Running",
        "usage": "/info?mail=example@gmail.com"
    })

@app.route('/info', methods=['GET'])
def mail_info():
    email = request.args.get('mail')
    if not email:
        return jsonify({"success": False, "error": "Please provide ?mail= parameter"}), 400

    if "@" not in email:
        return jsonify({"success": False, "error": "Invalid email format"}), 400

    try:
        domain = email.split("@")[-1].strip().lower()

        # --- MX RECORDS ---
        try:
            resolver = dns.resolver.Resolver()
            resolver.timeout = 5
            resolver.lifetime = 5
            mx_records = [str(r.exchange).rstrip('.') for r in resolver.resolve(domain, "MX")]
        except Exception:
            mx_records = []

        # --- DOMAIN IP ---
        try:
            ip_addr = socket.gethostbyname(domain)
        except Exception:
            ip_addr = "Unknown"

        # --- ISP + LOCATION ---
        isp = "Unknown"
        location = "Unknown"
        if ip_addr != "Unknown":
            try:
                ipinfo = requests.get(f"http://ip-api.com/json/{ip_addr}", timeout=5).json()
                isp = ipinfo.get("isp", "Unknown")
                location = f"{ipinfo.get('city', 'Unknown')}, {ipinfo.get('country', 'Unknown')}"
            except Exception:
                pass

        # --- DISPOSABLE CHECK ---
        disposable_list = ["tempmail.com", "yopmail.com", "guerrillamail.com", "10minutemail.com"]
        is_disposable = "Yes" if domain in disposable_list else "No"

        # --- BREACH CHECK (Simplified) ---
        # Note: HIBP requires API Key. This is a basic placeholder or use a free alternative.
        breaches = "API Key Required for Live Check"

        return jsonify({
            "success": True,
            "data": {
                "email": email,
                "domain": domain,
                "ip_address": ip_addr,
                "mx_records": mx_records,
                "isp": isp,
                "location": location,
                "disposable": is_disposable,
                "provider": "Gmail" if "gmail" in domain else "Other"
            }
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# Vercel needs this
app = app
