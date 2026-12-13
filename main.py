from flask import Flask

from flask import render_template
from flask import jsonify
from flask import request
from flask import send_from_directory
from flask import Response
from flask import abort

import os
import re

from json import load as json_load

from core.player import  get_current_playdata, sync_check

app = Flask(__name__)

config_data = json_load(open(os.path.join(
    "data",
    "config.json"
)))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/videos/<video_id>")
def get_current_video(video_id:str):

    if not re.fullmatch(r"[a-zA-Z0-9_-]+....", video_id):
        abort(404)

    for directory in config_data['video_paths']:
        if os.path.isfile(os.path.join(directory,video_id)):
            return send_from_directory(directory,video_id)

    return jsonify({"error":"File not found!"}),404

@app.route("/cast/")
def cast_id():
    generator_result = get_current_playdata()
    return jsonify({
        "video_uri":generator_result[0],
        "stamp":generator_result[1],
        "status":"Okay"
    }),200

@app.route("/sync/")
def check_if_synced():
    sync_data = sync_check(request.args)
    return jsonify({
        "is_synced":sync_data[0],
        "change_to":sync_data[1],
        "timestamp":sync_data[2],
        "relative_time":sync_data[3],
        "session_time":sync_data[4]
    })

app.run("0.0.0.0",80,debug=False)