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


STANDALONE = ROOT / "usr/bin/emulationstation-standalone"
RAN = ROOT / "tmp/standalone.ran"
KEEP = ROOT / "userdata/system/canica-boot"


def takeover():
    """Canica is the menu at every power-on, and no KNULLI setting changes for it. KNULLI starts its menu
    before user services. On the first start after power-on, once Canica is in place, the service stops
    that menu while it still loads (its web API refusing connections, no game running; with a game booked,
    once it holds the screen), and KNULLI's loop starts it again as Canica's. Later starts leave a loading menu alone. When Canica cannot
    run, the factory menu stays. A power-off prepares nothing: a console without Canica's service powers
    on to KNULLI's menu."""
    flag = ROOT / "var/run/emulationstation-standalone"
    powered_on = ROOT / "var/run/canica/powered-on"
    CONF.write_text("system.services=canica\n")
    conf = CONF.read_bytes()
    # Stands in for KNULLI's loop: the service must never start a menu of its own
    STANDALONE.write_text("#!/bin/bash\ntouch /tmp/standalone.ran\n")
    STANDALONE.chmod(0o755)
    RAN.unlink(missing_ok=True)

    def power_on_start(ok=True):
        """A start as KNULLI's services make it at power-on: KNULLI's loop and its menu already run"""
        powered_on.unlink(missing_ok=True)
        flag.touch()
        code = subprocess.call(["chroot", ROOT, "env", "__SERVICE__canica=1", "bash", SERVICE, "start"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert (code == 0) == ok, "Resultado inesperado del arranque: %d" % code

    def power_off():
        """KNULLI stops each service that is on"""
        before = CONF.read_bytes()
        subprocess.check_call(["chroot", ROOT, "env", "__SERVICE__canica=1", "bash", SERVICE, "stop"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert CONF.read_bytes() == before, "Cambió un ajuste de KNULLI"

    def stopped(menu, seconds):
        """The factory menu ended by the service's TERM within the time given"""
        for _ in range(seconds * 10):
            if menu.poll() is not None:
                return menu.returncode == -15
            time.sleep(0.1)
        return False

    def stays(menu, seconds=4):
        time.sleep(seconds)
        return menu.poll() is None

    # Power-on: the factory menu, still loading, stops once Canica is in place, on screen or not yet
    for screen in (True, False):
        with factory_menu(screen=screen) as menu:
            power_on_start()
            assert stopped(menu, 10), "El menú de fábrica siguió cargando al encender"
        power_off()
    # With a game the quick resume booked, the menu runs it before its window: left alone until it holds
    # the screen. A booked game whose file is gone is not run, and does not count.
    rom = ROOT / "userdata/roms/reservado.gba"
    rom.parent.mkdir(parents=True, exist_ok=True)
    CONF.write_text("system.services=canica\nglobal.bootgame.path=/userdata/roms/reservado.gba\n")
    with factory_menu(screen=False) as menu:
        power_on_start()
        assert stopped(menu, 10), "Un juego reservado sin archivo retuvo el menú de fábrica"
    power_off()
    rom.write_bytes(b"ROM")
    with factory_menu(screen=False) as menu:
        power_on_start()
        assert stays(menu), "Se detuvo el menú de fábrica antes de lanzar el juego reservado"
    # The same menu, past its window: started from the factory file the service kept, as Canica is already
    # in place
    later = ROOT / "tmp/factory/emulationstation"
    later.parent.mkdir(exist_ok=True)
    later.symlink_to("/var/run/canica/emulationstation.stock")
    with factory_menu(executable="/tmp/factory/emulationstation") as menu:
        assert stopped(menu, 10), "El menú de fábrica siguió cargando tras abrir su ventana"
    later.unlink()
    later.parent.rmdir()
    power_off()
    rom.unlink()
    CONF.write_bytes(conf)
    # A game the quick resume started from the factory menu: left alone however long it lasts, then the
    # menu stops while it loads
    game = ROOT / "tmp/emulatorlauncher"
    game.write_text("#!/bin/bash\nsleep 6\n")
    game.chmod(0o755)
    with factory_menu() as menu:
        playing = subprocess.Popen(["chroot", ROOT, "/tmp/emulatorlauncher"])
        try:
            power_on_start()
            assert stays(menu), "Se detuvo el menú de fábrica durante un juego"
            playing.wait(timeout=10)
        finally:
            playing.kill()
        assert stopped(menu, 10), "El menú de fábrica siguió tras el juego reanudado"
    game.unlink()
    power_off()
    # Later starts (the updater's restart, Canica turned on in Services) never stop a loading menu
    with factory_menu() as menu:
        service("start")
        assert stays(menu), "Un inicio que no era de encendido detuvo el menú de fábrica"
    service("stop")
    # Canica cannot run (a kit file missing) or its kit is held: the factory menu stays
    theme_file = ROOT / "userdata/themes/es-theme-canica/art/l1.png"
    theme_file.rename(ROOT / "tmp/l1.png")
    with factory_menu() as menu:
        power_on_start(ok=False)
        assert stays(menu), "Sin menú cuando Canica no pudo activarse"
    (ROOT / "tmp/l1.png").rename(theme_file)
    service("stop")
    hold = ROOT / "userdata/system/canica-updates/hold"
    hold.write_text(subprocess.check_output(["sha256sum", ROOT / "userdata/system/canica/SHA256SUMS"], text=True).split()[0] + "\n")
    with factory_menu() as menu:
        power_on_start()
        assert stays(menu), "Sin menú con el kit retenido"
    hold.unlink()
    power_off()
    # KNULLI's tools stop or restart the service while the console runs: nothing of KNULLI's changes
    for action in ("restart", "stop"):
        subprocess.check_call(["chroot", ROOT, "knulli-services", action, "canica"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL)
        assert CONF.read_bytes() == conf, "knulli-services %s cambió un ajuste de KNULLI" % action
    assert not RAN.exists(), "El servicio arrancó un menú"
    STANDALONE.unlink()


def start_code():
    return subprocess.call(["chroot", ROOT, "bash", SERVICE, "start"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def kit_signature():
    """The full read of the kit runs only when one of its files was written since the last one passed:
    a write with the file's size and times put back is read all the same (its inode's change time is
    in the signature). What decides whether there is a menu (the engine, launcher, watchdog and manifest
    copied to /var/run) is checked against the index at every start, even against a forged signature.
    The factory frontend is read in full only when its identity changed."""
    theme_file = ROOT / "userdata/themes/es-theme-canica/theme.xml"
    original = theme_file.read_bytes()
    stamp = theme_file.stat()
    (KEEP / "verified").unlink(missing_ok=True)
    service("start")
    service("stop")
    assert (KEEP / "verified").is_file(), "No se guardó la firma del kit comprobado"
    service("start")
    service("stop")
    with open(theme_file, "r+b") as f:
        f.write(b"X")
    os.utime(theme_file, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
    assert start_code() == 1, "Un archivo reescrito con sus tiempos de antes pasó sin leerse"
    theme_file.write_bytes(original)
    service("start")
    service("stop")
    # A launcher changed in the kit, with a signature forged for it: its copy is refused
    launcher = ROOT / "userdata/system/canica/launcher"
    kept_launcher = launcher.read_bytes()
    launcher.write_bytes(kept_launcher.replace(b"#!/bin/bash", b"#!/bin/bash", 1) + b"exit 0\n")
    forged = subprocess.check_output(["chroot", ROOT, "bash", "-c",
        'pack=/userdata/system/canica; eval "$(sed -n "/^signature() {/,/^}/p" ' + SERVICE + ')"; signature'],
        text=True).strip()
    assert len(forged) == 64
    (KEEP / "verified").write_text(forged + "\n")
    (ROOT / "var/run/canica/launcher").unlink()
    assert start_code() == 1, "Se copió un lanzador modificado"
    assert not (ROOT / "var/run/canica/launcher").exists() and not (ROOT / "var/run/canica/launcher.new").exists()
    launcher.write_bytes(kept_launcher)
    service("start")
    service("stop")
    # The factory frontend: its identity is kept after a full read; a stale record only costs a full read
    stock_record = KEEP / "stock"
    assert stock_record.read_text().split()[-1] == "d02c1f349952151ba5cd5b67125e848e95279483230d1582203efd44cf37af64"
    stock_record.write_text("0 0 0 0 0 d02c1f349952151ba5cd5b67125e848e95279483230d1582203efd44cf37af64\n")
    service("start")
    service("stop")
    assert stock_record.read_text().split()[0] != "0", "No se renovó la identidad del frontend de fábrica"
    factory = ROOT / "usr/bin/emulationstation"
    kept_factory = factory.read_bytes()
    fstamp = factory.stat()
    with open(factory, "r+b") as f:
        f.seek(4096)
        f.write(b"X")
    os.utime(factory, ns=(fstamp.st_atime_ns, fstamp.st_mtime_ns))
    assert start_code() == 1, "Un frontend de fábrica cambiado pasó por su identidad guardada"
    factory.write_bytes(kept_factory)
    os.utime(factory, ns=(fstamp.st_atime_ns, fstamp.st_mtime_ns))
    service("start")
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
    # A malformed line in KNULLI's settings does not make Canica pass for turned off at power-off
    CONF.write_text(plain + "suelta\n")
    service("stop")
    CONF.write_text(plain)
    assert boot.read_bytes() == logo("iris"), "Una línea mal formada en los ajustes devolvió el logo de KNULLI"
    # Turned off in Services: KNULLI disables it (the services setting emptied, or gone with the last
    # one), then stops it
    for services in ("system.services=\n", ""):
        service("start")
        CONF.write_text(services)
        service("stop")
        CONF.write_text(plain)
        assert boot.read_bytes() == b"KNULLI 2\n" and read_only(), "Faltó devolver el logo de KNULLI"
    assert not list((ROOT / "boot").glob("*.canica")), "Quedó una copia a medias en /boot"
    settings.unlink()


@contextmanager
def factory_menu(screen=True, executable="/usr/bin/emulationstation"):
    """The factory menu at power-on, still loading: its process runs, its web API refuses connections.
    On screen, it holds /dev/fb0 open (a full pipe there keeps it waiting), as the menu does from its
    window on; otherwise it holds only an anonymous pipe, as before its window."""
    fifo = ROOT / "dev/fb0"
    if screen:
        assert not fifo.exists(), "Ya hay un /dev/fb0 en el contenedor"
        os.mkfifo(fifo)
        read_fd = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
        write_fd = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK)
    else:
        read_fd, write_fd = os.pipe()
        os.set_blocking(write_fd, False)
    try:
        while True:
            os.write(write_fd, b"X" * 4096)
    except BlockingIOError:
        os.set_blocking(write_fd, True)
    try:
        process = subprocess.Popen(["chroot", ROOT, executable, "--help"], stdout=write_fd,
                                   stderr=subprocess.DEVNULL)
    finally:
        os.close(write_fd)
    try:
        factory = subprocess.check_output(["chroot", ROOT, "stat", "-L", "-c", "%d %i", executable], text=True).split()
        for _ in range(100):
            exe = os.stat(Path("/proc", str(process.pid), "exe"))
            if [str(exe.st_dev), str(exe.st_ino)] == factory:
                break
            time.sleep(0.02)
        else:
            raise RuntimeError("No se encontró el menú de fábrica")
        yield process
    finally:
        if process.poll() is None:
            process.kill()
        os.close(read_fd)
        process.wait(timeout=5)
        if screen:
            fifo.unlink()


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
    takeover()
    kit_signature()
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
    print("Menú de fábrica detenido al encender mientras carga, sin juego en curso y pasado el reservado, ajustes de KNULLI intactos, firmas del kit y del frontend, juego activo respetado, salida limpia, estados de reactivación y logo de arranque verificados.")


if __name__ == "__main__":
    main()
