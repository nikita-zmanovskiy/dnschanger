import subprocess
import sys
import ctypes

# Настройки DNS
DNS_SERVERS = ["176.99.11.77", "80.78.247.254"]

def is_admin():
    """Проверка, запущен ли скрипт от имени администратора."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def get_wifi_interface():
    """Попытка найти имя беспроводного интерфейса автоматически."""
    try:
        output = subprocess.check_output('netsh interface show interface', encoding='cp866')
        for line in output.split('\n'):
            if 'Беспроводная' in line or 'Wi-Fi' in line:
                # Извлекаем имя интерфейса (обычно это последнее слово в строке)
                parts = line.split()
                if parts:
                    return parts[-1]
    except Exception as e:
        print(f"Ошибка при поиске интерфейса: {e}")
    return "Wi-Fi"  # Значение по умолчанию

INTERFACE_NAME = "Беспроводная сеть"
def set_dns():
    print(f"⚙️ Настройка DNS для: {INTERFACE_NAME}...")
    try:
        # Установка основного DNS
        subprocess.run(
            f'netsh interface ip set dns name="{INTERFACE_NAME}" static {DNS_SERVERS[0]}',
            shell=True, check=True, capture_output=True
        )
        # Добавление вторичного DNS
        if len(DNS_SERVERS) > 1:
            subprocess.run(
                f'netsh interface ip add dns name="{INTERFACE_NAME}" {DNS_SERVERS[1]} index=2',
                shell=True, check=True, capture_output=True
            )
        print(f"✅ Установлены DNS: {', '.join(DNS_SERVERS)}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при установке: {e.stderr.decode('cp866')}")

def reset_dns():
    print(f"🔄 Сброс настроек DNS для: {INTERFACE_NAME}...")
    try:
        # Перевод в режим DHCP гарантированно очищает статические записи
        subprocess.run(
            f'netsh interface ip set dns name="{INTERFACE_NAME}" source=dhcp',
            shell=True, check=True, capture_output=True
        )
        print("✅ DNS успешно возвращен в автоматический режим (DHCP)")
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка при сбросе: {e.stderr.decode('cp866')}")

if __name__ == "__main__":
    if not is_admin():
        print("!!! ОШИБКА: Запустите терминал (CMD/PowerShell) от имени АДМИНИСТРАТОРА !!!")
        sys.exit(1)

    if len(sys.argv) != 2:
        print("Использование: python dns_script.py on | off")
        sys.exit(1)

    choice = sys.argv[1].lower()
    if choice == "on":
        set_dns()
    elif choice == "off":
        reset_dns()
    else:
        print("Используйте 'on' для включения или 'off' для выключения.")