#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3

conn = sqlite3.connect("pinfra.db")
cur = conn.cursor()

cur.execute("SELECT COUNT(*) FROM requisiciones")
total = cur.fetchone()[0]
print(total)

conn.close()
