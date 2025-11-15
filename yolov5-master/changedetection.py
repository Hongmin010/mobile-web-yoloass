import os
import pathlib
from datetime import datetime

import cv2
import requests


class ChangeDetection:
    def __init__(self, names):
        self.result_prev = [0 for _ in range(len(names))]

        self.HOST = "https://hongmin010.pythonanywhere.com/"   
        self.username = "supersuper"               
        self.password = "test"            

        self.token = ""
        self.title = ""
        self.text = ""

        res = requests.post(
            self.HOST + "/api-token-auth/",
            data={"username": self.username, "password": self.password},
        )
        res.raise_for_status()
        self.token = res.json()["token"]
        print("JWT token:", self.token)

    def add(self, names, detected_current, save_dir, image):
        self.title = ""
        self.text = ""
        change_flag = 0

        for i, (prev, cur) in enumerate(zip(self.result_prev, detected_current)):
            if prev == 0 and cur == 1:
                change_flag = 1
                self.title = names[i]
                self.text += names[i] + ", "

        self.result_prev = detected_current[:]

        if change_flag:
            self.send(save_dir, image)

    def send(self, save_dir, image):
        """이미지 파일로 저장하고 Django 서버에 POST"""
        now = datetime.now()
        now_iso = now.isoformat()

        base_dir = pathlib.Path(os.getcwd()) / save_dir / "detected" / str(now.year) / str(now.month) / str(now.day)
        base_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{now.hour}-{now.minute}-{now.second}-{now.microsecond}.jpg"
        full_path = base_dir / filename

        dst = cv2.resize(image, dsize=(320, 240), interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(full_path), dst)

        headers = {
            "Authorization": f"JWT {self.token}",
            "Accept": "application/json",
        }
        data = {
            "title": self.title,
            "text": self.text,
            "created_date": now_iso,
            "published_date": now_iso,
        }

        with open(full_path, "rb") as f:
            files = {"image": f}
            res = requests.post(self.HOST + "/api_root/Post/", data=data, files=files, headers=headers)
            print("Django response:", res.status_code, res.text)
