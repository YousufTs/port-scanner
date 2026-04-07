import socket
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# ANSI цвета для вывода
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

# Блокировка для безопасного вывода в консоль
print_lock = threading.Lock()

def scan_port(target: str, port: int, timeout: float = 1.0) -> bool:
    """Проверяет открыт ли порт на целевом хосте"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((target, port))
        sock.close()
        return result == 0
    except socket.gaierror:
        raise ValueError(f"Не удалось разрешить хост: {target}")
    except socket.error as e:
        raise ConnectionError(f"Ошибка соединения: {e}")

def scan_single_port(target: str, port: int, timeout: float) -> tuple:
    """Сканирует один порт и возвращает результат"""
    try:
        if scan_port(target, port, timeout):
            return (port, True)
    except Exception:
        pass
    return (port, False)

def scan_ports(target: str, start_port: int = 1, end_port: int = 1024, timeout: float = 1.0, max_threads: int = 100) -> List[int]:
    """Сканирует диапазон портов многопоточно и возвращает список открытых"""
    open_ports = []

    # Создаём пул потоков
    with ThreadPoolExecutor(max_workers=max_threads) as executor:
        # Запускаем сканирование всех портов параллельно
        futures = {executor.submit(scan_single_port, target, port, timeout): port
                   for port in range(start_port, end_port + 1)}

        # Обрабатываем результаты по мере завершения
        for future in as_completed(futures):
            try:
                port, is_open = future.result()
                if is_open:
                    open_ports.append(port)
                    with print_lock:
                        print(f"{Colors.GREEN}[+] Порт {port} открыт{Colors.RESET}")
            except (ValueError, ConnectionError) as e:
                raise e
            except Exception:
                continue

    # Сортируем порты по возрастанию
    open_ports.sort()
    return open_ports
