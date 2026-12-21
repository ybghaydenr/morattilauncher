import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk
import minecraft_launcher_lib as mll
mc_dir = os.path.expanduser("~/morattilauncher/mc")
def child_env():
    env = dict(os.environ)
    original = env.pop("LD_LIBRARY_PATH_ORIG", None)
    if original is not None:
        env["LD_LIBRARY_PATH"] = original
    else:
        env.pop("LD_LIBRARY_PATH", None)
    return env
def launch(version, username, ram):
    try:
        mll.install.install_minecraft_version(version, mc_dir)
        options = mll.utils.generate_test_options()
        options["username"] = username
        options["jvmArguments"] = [f"-Xmx{ram}G"]
        cmd = mll.command.get_minecraft_command(version, mc_dir, options)
        result["text"] = "GO! GO! GO! GO! GO!"
        code = subprocess.run(cmd, cwd=mc_dir, env=child_env()).returncode
        result["text"] = "READY TO START" if code == 0 else f"Fuck you code {code}"
    except Exception as e:
        result["text"] = f"Error: {e}"
def play():
    global worker
    name = username_var.get().strip()
    if not name:
        status.config(text="what name to use")
        return
    result["text"] = "checking and downloading game"
    button.config(state="disabled")
    worker = threading.Thread(
        target=launch,
        args=(version_var.get(), name, ram_var.get()),
        daemon=True,
    )
    worker.start()
    update()
def update():
    status.config(text=result["text"])
    if worker.is_alive():
        root.after(200, update)
    else:
        button.config(state="normal")
releases = [v["id"] for v in mll.utils.get_version_list() if v["type"] == "release"]
latest = mll.utils.get_latest_version()["release"]
result = {"text": "READY TO START"}
worker = None
root = tk.Tk()
root.title("moratti launcher")
root.resizable(False, False)
frame = ttk.Frame(root, padding=16)
frame.grid()
username_var = tk.StringVar(value="Lockycreator")
version_var = tk.StringVar(value=latest)
ram_var = tk.IntVar(value=4)
ttk.Label(frame, text="player name").grid(row=0, column=0, sticky="w", pady=4)
ttk.Entry(frame, textvariable=username_var).grid(row=0, column=1, sticky="ew")
ttk.Label(frame, text="version").grid(row=1, column=0, sticky="w", pady=4)
ttk.Combobox(frame, textvariable=version_var, values=releases,
             state="readonly").grid(row=1, column=1, sticky="ew")
ttk.Label(frame, text="how much ram (IN GB)").grid(row=2, column=0, sticky="w", pady=4)
ttk.Spinbox(frame, from_=1, to=16, textvariable=ram_var,
            state="readonly").grid(row=2, column=1, sticky="ew")
button = ttk.Button(frame, text="START!!!", command=play)
button.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 4))
status = ttk.Label(frame, text="READY TO PLAY", wraplength=280)
status.grid(row=4, column=0, columnspan=2)
root.mainloop()
