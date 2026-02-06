from flask import Flask, render_template, request, jsonify
import socket
import subprocess
import platform
import re
import requests
from typing import Dict, Any
from functools import wraps
from datetime import datetime, timedelta
import html

app = Flask(__name__)

# Rate limiting storage (in-memory for simplicity)
rate_limit_storage = {}

# Rate limiting configuration
RATE_LIMIT_REQUESTS = 10  # requests per window
RATE_LIMIT_WINDOW = 60  # seconds

def get_client_ip():
    """Get the client's IP address"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    return request.remote_addr

def rate_limit(f):
    """Rate limiting decorator"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        client_ip = get_client_ip()
        current_time = datetime.now()
        
        # Clean old entries
        expired_keys = [
            ip for ip, data in rate_limit_storage.items()
            if current_time - data['reset_time'] > timedelta(seconds=RATE_LIMIT_WINDOW)
        ]
        for key in expired_keys:
            del rate_limit_storage[key]
        
        # Check rate limit
        if client_ip in rate_limit_storage:
            data = rate_limit_storage[client_ip]
            if current_time < data['reset_time']:
                if data['count'] >= RATE_LIMIT_REQUESTS:
                    return jsonify({
                        'error': 'Rate limit exceeded. Please wait before making more requests.',
                        'retry_after': int((data['reset_time'] - current_time).total_seconds())
                    }), 429
                data['count'] += 1
            else:
                rate_limit_storage[client_ip] = {
                    'count': 1,
                    'reset_time': current_time + timedelta(seconds=RATE_LIMIT_WINDOW)
                }
        else:
            rate_limit_storage[client_ip] = {
                'count': 1,
                'reset_time': current_time + timedelta(seconds=RATE_LIMIT_WINDOW)
            }
        
        return f(*args, **kwargs)
    return decorated_function

def sanitize_input(input_string: str, max_length: int = 255) -> str:
    """Sanitize user input to prevent XSS and injection attacks"""
    if not input_string:
        return ""
    
    # Remove any null bytes
    input_string = input_string.replace('\x00', '')
    
    # Limit length
    input_string = input_string[:max_length]
    
    # Strip whitespace
    input_string = input_string.strip()
    
    # HTML escape
    input_string = html.escape(input_string)
    
    # Remove any control characters except space
    input_string = ''.join(char for char in input_string if char.isprintable() or char.isspace())
    
    return input_string

def validate_ip(ip: str) -> bool:
    """Validate IP address format"""
    # Sanitize first
    ip = sanitize_input(ip, 45)
    
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    parts = ip.split('.')
    return all(0 <= int(part) <= 255 for part in parts)

def validate_domain(domain: str) -> bool:
    """Validate domain name format"""
    # Sanitize first
    domain = sanitize_input(domain, 253)
    
    # Check for suspicious characters
    if any(char in domain for char in ['<', '>', '"', "'", ';', '&', '|', '`', '$', '(', ')', '{', '}', '[', ']']):
        return False
    
    pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$'
    return bool(re.match(pattern, domain)) and len(domain) <= 253

def validate_port(port: str) -> bool:
    """Validate port number"""
    try:
        port_num = int(port)
        return 1 <= port_num <= 65535
    except ValueError:
        return False

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/ip-lookup', methods=['POST'])
@rate_limit
def ip_lookup():
    """Get IP information using ip-api.com"""
    try:
        data = request.get_json()
        ip_address = sanitize_input(data.get('ip', ''), 45).strip()
        
        if not ip_address:
            return jsonify({'error': 'IP address is required'}), 400
        
        if not validate_ip(ip_address):
            return jsonify({'error': 'Invalid IP address format'}), 400
        
        # Call ip-api.com free API
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=5)
        
        if response.status_code == 200:
            ip_data = response.json()
            
            if ip_data.get('status') == 'fail':
                return jsonify({'error': ip_data.get('message', 'Invalid IP')}), 400
            
            result = {
                'ip': ip_data.get('query'),
                'country': ip_data.get('country'),
                'countryCode': ip_data.get('countryCode'),
                'region': ip_data.get('regionName'),
                'city': ip_data.get('city'),
                'zip': ip_data.get('zip'),
                'lat': ip_data.get('lat'),
                'lon': ip_data.get('lon'),
                'timezone': ip_data.get('timezone'),
                'isp': ip_data.get('isp'),
                'org': ip_data.get('org'),
                'as': ip_data.get('as')
            }
            return jsonify(result), 200
        else:
            return jsonify({'error': 'Failed to fetch IP information'}), 500
            
    except requests.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/dns-lookup', methods=['POST'])
@rate_limit
def dns_lookup():
    """Perform DNS lookup for a domain"""
    try:
        data = request.get_json()
        domain = sanitize_input(data.get('domain', ''), 253).strip()
        
        if not domain:
            return jsonify({'error': 'Domain name is required'}), 400
        
        if not validate_domain(domain):
            return jsonify({'error': 'Invalid domain name format'}), 400
        
        result = {
            'domain': domain,
            'records': {}
        }
        
        # A Records (IPv4)
        try:
            a_records = socket.getaddrinfo(domain, None, socket.AF_INET)
            result['records']['A'] = list(set([record[4][0] for record in a_records]))
        except socket.gaierror:
            result['records']['A'] = []
        
        # AAAA Records (IPv6)
        try:
            aaaa_records = socket.getaddrinfo(domain, None, socket.AF_INET6)
            result['records']['AAAA'] = list(set([record[4][0] for record in aaaa_records]))
        except socket.gaierror:
            result['records']['AAAA'] = []
        
        # MX Records (using nslookup as fallback)
        try:
            mx_output = subprocess.check_output(
                ['nslookup', '-type=MX', domain],
                stderr=subprocess.STDOUT,
                timeout=5,
                universal_newlines=True
            )
            mx_records = re.findall(r'mail exchanger = \d+ (.+)', mx_output)
            result['records']['MX'] = [mx.rstrip('.') for mx in mx_records]
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
            result['records']['MX'] = []
        
        # NS Records
        try:
            ns_output = subprocess.check_output(
                ['nslookup', '-type=NS', domain],
                stderr=subprocess.STDOUT,
                timeout=5,
                universal_newlines=True
            )
            ns_records = re.findall(r'nameserver = (.+)', ns_output)
            result['records']['NS'] = [ns.rstrip('.') for ns in ns_records]
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
            result['records']['NS'] = []
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({'error': f'DNS lookup failed: {str(e)}'}), 500

@app.route('/api/ping', methods=['POST'])
@rate_limit
def ping_host():
    """Ping a host and return latency"""
    try:
        data = request.get_json()
        host = sanitize_input(data.get('host', ''), 253).strip()
        
        if not host:
            return jsonify({'error': 'Host is required'}), 400
        
        # Validate host (IP or domain)
        if not (validate_ip(host) or validate_domain(host)):
            return jsonify({'error': 'Invalid host format'}), 400
        
        # Determine ping command based on OS
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        count = '4'
        
        # Execute ping command with shell=False for security
        command = ['ping', param, count, host]
        
        try:
            output = subprocess.check_output(
                command,
                stderr=subprocess.STDOUT,
                timeout=10,
                universal_newlines=True
            )
            
            # Parse output for statistics
            result = {
                'host': host,
                'success': True,
                'output': output,
                'packets_sent': 4,
                'packets_received': 0,
                'packet_loss': '100%',
                'avg_latency': None
            }
            
            # Extract packet statistics
            if platform.system().lower() == 'windows':
                received_match = re.search(r'Received = (\d+)', output)
                loss_match = re.search(r'\((\d+)% loss\)', output)
                time_match = re.search(r'Average = (\d+)ms', output)
            else:
                received_match = re.search(r'(\d+) received', output)
                loss_match = re.search(r'(\d+(?:\.\d+)?)% packet loss', output)
                time_match = re.search(r'avg/.*?= [\d.]+/([\d.]+)/', output)
            
            if received_match:
                result['packets_received'] = int(received_match.group(1))
            if loss_match:
                result['packet_loss'] = f"{loss_match.group(1)}%"
            if time_match:
                result['avg_latency'] = f"{time_match.group(1)} ms"
            
            return jsonify(result), 200
            
        except subprocess.CalledProcessError as e:
            # Ping failed (host unreachable)
            return jsonify({
                'host': host,
                'success': False,
                'error': 'Host unreachable or timeout',
                'output': e.output
            }), 200
            
        except subprocess.TimeoutExpired:
            return jsonify({'error': 'Ping timeout - host did not respond'}), 500
            
    except Exception as e:
        return jsonify({'error': f'Ping failed: {str(e)}'}), 500

@app.route('/api/port-check', methods=['POST'])
@rate_limit
def port_check():
    """Check if a port is open on a host"""
    try:
        data = request.get_json()
        host = sanitize_input(data.get('host', ''), 253).strip()
        port = sanitize_input(data.get('port', ''), 10).strip()
        
        if not host or not port:
            return jsonify({'error': 'Host and port are required'}), 400
        
        if not (validate_ip(host) or validate_domain(host)):
            return jsonify({'error': 'Invalid host format'}), 400
        
        if not validate_port(port):
            return jsonify({'error': 'Invalid port number (1-65535)'}), 400
        
        port_num = int(port)
        
        # Attempt to connect to the port
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        
        try:
            result_code = sock.connect_ex((host, port_num))
            sock.close()
            
            if result_code == 0:
                status = 'open'
                message = f'Port {port_num} is OPEN on {host}'
            else:
                status = 'closed'
                message = f'Port {port_num} is CLOSED on {host}'
            
            return jsonify({
                'host': host,
                'port': port_num,
                'status': status,
                'message': message
            }), 200
            
        except socket.gaierror:
            return jsonify({'error': 'Could not resolve hostname'}), 400
        except socket.timeout:
            return jsonify({
                'host': host,
                'port': port_num,
                'status': 'filtered/timeout',
                'message': f'Port {port_num} timeout - may be filtered'
            }), 200
        finally:
            sock.close()
            
    except Exception as e:
        return jsonify({'error': f'Port check failed: {str(e)}'}), 500

if __name__ == '__main__':
    import os
    debug_mode = os.environ.get('FLASK_DEBUG', 'False') == 'True'
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)