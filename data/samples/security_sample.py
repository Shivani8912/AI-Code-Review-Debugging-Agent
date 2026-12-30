"""Sample Python file containing intentional security risks for testing."""

import hashlib
import os
import pickle
import sqlite3
import subprocess

API_KEY = "example_fake_secret_value_12345"
DB_PASSWORD = "hardcoded_dummy_password"


def run_demo(user_input):
    eval(user_input)
    os.system("echo " + user_input)
    subprocess.run("ls", shell=True)
    pickle.loads(b"placeholder")
    hashlib.md5(b"demo")
    conn = sqlite3.connect(":memory:")
    conn.execute(f"SELECT * FROM users WHERE name = '{user_input}'")
