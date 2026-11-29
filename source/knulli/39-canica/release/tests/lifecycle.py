"""Exercise the service with real ARM64 processes and a simulated local status API."""
import http.server
import os
import subprocess
import threading
import time
from contextlib import contextmanager
from pathlib import Path


ROOT = Path("/sc")
SERVICE = "/userdata/system/services/canica"


def service(action):
    return subprocess.check_output(
        ["chroot", ROOT, "bash", SERVICE, action], text=True, stderr=subprocess.DEVNULL
    ).strip()


CONF = ROOT / "userdata/system/knulli.conf"


def held_factory_menu():
    """A factory menu process that stays alive until its pipe is read: (process, read end)."""
    read_fd, write_fd = os.pipe()
    os.set_blocking(write_fd, False)
    try:
        while True:
            os.write(write_fd, b"X" * 4096)
    except BlockingIOError:
        os.set_blocking(write_fd, True)
    process = subprocess.Popen(["chroot", ROOT, "/usr/bin/emulationstation", "--help"],
                               stdout=write_fd, stderr=subprocess.DEVNULL)
    os.close(write_fd)
    exe = Path("/proc", str(process.pid), "exe")
    for _ in range(100):
        if exe.samefile(ROOT / "usr/bin/emulationstation"):
            break
        time.sleep(0.02)
    return process, read_fd


def boot_stop():
    """At power-on the factory menu that is still loading (its web API silent) stops at once, so KNULLI
    starts Canica's menu without loading the factory one in full first; not when quick resume booked a
    game for power-on, which that menu starts before its web API answers."""
    booting = ["chroot", ROOT, "env", "CANICA_BOOT_WINDOW=999999999", "bash", SERVICE, "start"]
    plain = CONF.read_text()
    CONF.write_text(plain + "global.bootgame.path=/userdata/roms/gb/Demo.gb\n")
    process, read_fd = held_factory_menu()
    try:
        subprocess.check_call(booting, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(4)
        assert process.poll() is None, "Se detuvo el menú de fábrica con un juego reservado para el arranque"
    finally:
        os.close(read_fd)
        process.wait(timeout=5)
        CONF.write_text(plain)
    service("stop")

    process, read_fd = held_factory_menu()
    try:
        subprocess.check_call(booting, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert process.wait(timeout=8) == -15, "El menú de fábrica no se detuvo al arrancar"
    finally:
        os.close(read_fd)
        if process.poll() is None:
            process.kill()
    service("stop")


def boot_logo():
    """Canica's boot logo in the menu's palette, written only from a verified kit, not by the updater's
    restart and not on a low battery. KNULLI's is kept, a firmware update's included, and comes back
    only when Canica is turned off: not at power-off, when KNULLI stops every service that is on, nor
    when the updater restarts the service."""
    boot = ROOT / "boot/bootlogo.bmp"
    kit = ROOT / "userdata/system/canica/boot"
    kept = ROOT / "userdata/system/canica-boot/knulli.bmp"
    settings = ROOT / "userdata/system/configs/emulationstation/es_settings.cfg"
    battery = ROOT / "sys/class/power_supply/battery"
    plain = CONF.read_text()

    def read_only():
        return [line.split()[3].split(",")[0] for line in Path("/proc/mounts").read_text().splitlines()
                if line.split()[1] == str(ROOT / "boot")][-1] == "ro"

    def firmware_writes(data):
        subprocess.check_call(["mount", "-o", "remount,rw", str(ROOT / "boot")])
        boot.write_bytes(data)
        subprocess.check_call(["mount", "-o", "remount,ro", str(ROOT / "boot")])

    def palette(name):
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text('<?xml version="1.0"?>\n<config>\n\t<string name="subset.fosforo_style" value="%s" />\n'
                            '</config>\n' % name)

    def updater(action):
        subprocess.check_call(["chroot", ROOT, "env", "CANICA_UPDATER=1", "bash", SERVICE, action],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def logo(name):
        return (kit / ("bootlogo-%s.bmp" % name)).read_bytes()

    service("start")
    assert boot.read_bytes() == logo("iris"), "Falta el logo de Canica"
    assert kept.read_bytes() == b"KNULLI boot logo\n" and read_only(), "Logo de KNULLI sin guardar o /boot en escritura"
    service("stop")
    assert boot.read_bytes() == logo("iris"), "Se quitó el logo al apagar la consola"
    palette("ambar")
    service("start")
    assert boot.read_bytes() == logo("ambar") and read_only(), "El logo no siguió la paleta"
    CONF.write_text("system.services=\n")
    updater("stop")
    CONF.write_text(plain)
    assert boot.read_bytes() == logo("ambar"), "El actualizador quitó el logo"
    palette("iris")
    updater("start")
    assert boot.read_bytes() == logo("ambar"), "El reinicio del actualizador escribió en /boot"
    service("stop")
    battery.mkdir(parents=True)
    (battery / "capacity").write_text("10\n")
    (battery / "status").write_text("Discharging\n")
    service("start")
    assert boot.read_bytes() == logo("ambar"), "Se escribió en /boot con la batería baja"
    service("stop")
    for name in ("capacity", "status"):
        (battery / name).unlink()
    battery.rmdir()
    firmware_writes(b"KNULLI 2\n")
    service("start")
    assert boot.read_bytes() == logo("iris") and kept.read_bytes() == b"KNULLI 2\n", \
        "No se guardó el logo de una actualización de KNULLI"
    # Turned off in Services: KNULLI disables it, then stops it
    CONF.write_text("system.services=\n")
    service("stop")
    CONF.write_text(plain)
    assert boot.read_bytes() == b"KNULLI 2\n" and read_only(), "Faltó devolver el logo de KNULLI"
    assert not list((ROOT / "boot").glob("*.canica")), "Quedó una copia a medias en /boot"
    settings.unlink()


@contextmanager
def running_help(executable):
    # Blocking stdout keeps --help alive while the service checks the original inode.
    read_fd, write_fd = os.pipe()
    os.set_blocking(write_fd, False)
    try:
        while True:
            os.write(write_fd, b"X" * 4096)
    except BlockingIOError:
        os.set_blocking(write_fd, True)

    try:
        process = subprocess.Popen(
            ["chroot", ROOT, executable, "--help"], stdout=write_fd, stderr=subprocess.DEVNULL
        )
    finally:
        os.close(write_fd)
    try:
        proc_exe = Path("/proc", str(process.pid), "exe")
        for _ in range(100):
            if proc_exe.samefile(ROOT / executable.lstrip("/")):
                break
            time.sleep(0.02)
        else:
            raise RuntimeError("No se encontró el proceso esperado")
        yield
    finally:
        os.close(read_fd)
        process.wait(timeout=5)


class LocalAPI(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/quit":
            self.server.quit_requested.set()
        if self.path == "/runningGame":
            self.server.game_checked.set()
        self.send_response(self.server.game_status if self.path == "/runningGame" else 200)
        self.end_headers()

    def log_message(self, *args):
        pass


def main():
    if not Path("/.dockerenv").is_file() or not Path("/qa/scarab.squashfs").is_file():
        raise SystemExit("Ejecuta probar-servicio.sh en un contenedor de pruebas")
    (ROOT / "var/run/emulationstation-standalone").touch()
    boot_stop()
    with http.server.ThreadingHTTPServer(("127.0.0.1", 1234), LocalAPI) as server:
        server.quit_requested = threading.Event()
        server.game_checked = threading.Event()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for busy in (True, False):
                server.game_status = 200 if busy else 201
                server.quit_requested.clear()
                server.game_checked.clear()
                with running_help("/usr/bin/emulationstation"):
                    service("start")
                    assert server.game_checked.wait(5), "No se consultó la sesión"
                    if busy:
                        assert not server.quit_requested.wait(1), "Reinicio mientras se jugaba"
                    else:
                        assert server.quit_requested.wait(3), "Faltó solicitar la salida limpia"
                    service("stop")

            service("start")
            with running_help("/var/run/canica/bin/emulationstation"):
                assert service("status") == "Canica en ejecución"
                service("stop")
                assert "sigue en ejecución" in service("status")
                service("start")
                assert service("status") == "Canica en ejecución"
                service("stop")
            assert service("status") == "Servicio Canica inactivo"
            boot_logo()
            assert service("status") == "Servicio Canica inactivo"
        finally:
            server.shutdown()
    print("Menú de fábrica detenido al encender, juego activo respetado, salida limpia, estados de reactivación y logo de arranque verificados.")


if __name__ == "__main__":
    main()
