from flask import Flask, render_template, request, jsonify
from scanner import scan_ports
from datetime import datetime
import threading

app = Flask(__name__)

# Хранилище активных сканирований
active_scans = {}

@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan():
    """Запуск сканирования"""
    data = request.get_json()
    target = data.get('target', '').strip()
    start_port = int(data.get('start_port', 1))
    end_port = int(data.get('end_port', 1024))

    if not target:
        return jsonify({'error': 'Хост не может быть пустым'}), 400

    if start_port < 1 or end_port > 65535 or start_port > end_port:
        return jsonify({'error': 'Неверный диапазон портов'}), 400

    # Запускаем сканирование в отдельном потоке
    scan_id = f"{target}_{datetime.now().timestamp()}"
    active_scans[scan_id] = {'status': 'running', 'open_ports': [], 'progress': 0}

    def run_scan():
        try:
            open_ports = scan_ports(target, start_port, end_port, timeout=0.5)
            active_scans[scan_id]['open_ports'] = open_ports
            active_scans[scan_id]['status'] = 'completed'
        except Exception as e:
            active_scans[scan_id]['status'] = 'error'
            active_scans[scan_id]['error'] = str(e)

    thread = threading.Thread(target=run_scan)
    thread.start()

    return jsonify({
        'scan_id': scan_id,
        'message': 'Сканирование запущено',
        'target': target,
        'port_range': f"{start_port}-{end_port}"
    })

@app.route('/status/<scan_id>')
def status(scan_id):
    """Проверка статуса сканирования"""
    if scan_id not in active_scans:
        return jsonify({'error': 'Сканирование не найдено'}), 404

    return jsonify(active_scans[scan_id])

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
