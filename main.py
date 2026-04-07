import sys
from scanner import scan_ports, Colors
from datetime import datetime

def save_results(target: str, start_port: int, end_port: int, open_ports: list):
    """Сохраняет результаты сканирования в файл"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("results.txt", "a", encoding="utf-8") as f:
        f.write(f"\n{'='*50}\n")
        f.write(f"Дата и время: {timestamp}\n")
        f.write(f"Цель: {target}\n")
        f.write(f"Диапазон портов: {start_port}-{end_port}\n")
        f.write(f"Найдено открытых портов: {len(open_ports)}\n")
        if open_ports:
            f.write(f"Открытые порты: {', '.join(map(str, open_ports))}\n")
        else:
            f.write("Открытых портов не найдено\n")
        f.write(f"{'='*50}\n")

def main():
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*40}")
    print("       PORT SCANNER")
    print(f"{'='*40}{Colors.RESET}\n")

    # Получаем целевой хост от пользователя
    target = input(f"{Colors.YELLOW}Введите IP адрес или домен: {Colors.RESET}").strip()

    if not target:
        print(f"{Colors.RED}Ошибка: хост не может быть пустым{Colors.RESET}")
        sys.exit(1)

    # Получаем диапазон портов
    port_range = input(f"{Colors.YELLOW}Введите диапазон портов (например 1-1024 или нажмите Enter для 1-1024): {Colors.RESET}").strip()

    if not port_range:
        start_port, end_port = 1, 1024
    else:
        try:
            if '-' in port_range:
                start_port, end_port = map(int, port_range.split('-'))
            else:
                start_port = end_port = int(port_range)

            if start_port < 1 or end_port > 65535 or start_port > end_port:
                print(f"{Colors.RED}Ошибка: неверный диапазон портов (1-65535){Colors.RESET}")
                sys.exit(1)
        except ValueError:
            print(f"{Colors.RED}Ошибка: неверный формат диапазона{Colors.RESET}")
            sys.exit(1)

    print(f"\n{Colors.BLUE}Сканирование {Colors.BOLD}{target}{Colors.RESET}{Colors.BLUE}...{Colors.RESET}")
    print(f"{Colors.BLUE}Проверка портов {start_port}-{end_port}...{Colors.RESET}\n")

    try:
        # Запускаем сканирование
        open_ports = scan_ports(target, start_port=start_port, end_port=end_port, timeout=0.5)

        # Выводим результаты
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*40}{Colors.RESET}")
        if open_ports:
            print(f"{Colors.GREEN}{Colors.BOLD}Найдено открытых портов: {len(open_ports)}{Colors.RESET}")
            print(f"{Colors.GREEN}Открытые порты: {', '.join(map(str, open_ports))}{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}Открытых портов не найдено{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{'='*40}{Colors.RESET}")

        # Сохраняем результаты в файл
        save_results(target, start_port, end_port, open_ports)
        print(f"\n{Colors.GREEN}Результаты сохранены в results.txt{Colors.RESET}")

    except ValueError as e:
        print(f"\n{Colors.RED}Ошибка: {e}{Colors.RESET}")
        sys.exit(1)
    except ConnectionError as e:
        print(f"\n{Colors.RED}Ошибка соединения: {e}{Colors.RESET}")
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Сканирование прервано пользователем{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Непредвиденная ошибка: {e}{Colors.RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()
