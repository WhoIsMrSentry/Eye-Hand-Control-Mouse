# Copied/refactored eye main into src package
import cv2
import mediapipe as mp
import pyautogui
import tkinter as tk
from tkinter import ttk
import threading
import time
import numpy as np
import tkinter.messagebox as messagebox


def get_available_cameras():
    cameras = []
    for i in range(10):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cameras.append(i)
            cap.release()
    return cameras


def start_eye_tracking(camera_index):
    global cam
    if 'cam' in globals() and cam is not None:
        cam.release()

    cam = cv2.VideoCapture(camera_index)

    if not cam.isOpened():
        print(f"Kamera {camera_index} açılamadı!")
        return

    print(f"Kamera {camera_index} kullanılıyor")

    face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
    screen_w, screen_h = pyautogui.size()
    screen_x = 200
    screen_y = 200

    M = None
    smoothing_alpha = 0.20
    baseline_eye_open = None

    def calibrate():
        nonlocal M, baseline_eye_open
        calib_points = [
            (screen_w//2, screen_h//2),
            (int(screen_w*0.1), int(screen_h*0.1)),
            (int(screen_w*0.9), int(screen_h*0.1)),
            (int(screen_w*0.1), int(screen_h*0.9)),
            (int(screen_w*0.9), int(screen_h*0.9)),
        ]

        src_pts = []
        dst_pts = []

        for sx, sy in calib_points:
            pyautogui.moveTo(sx, sy)
            time.sleep(0.8)
            samples = []
            eye_open_samples = []
            for _ in range(25):
                ok, f = cam.read()
                if not ok:
                    continue
                f = cv2.flip(f, 1)
                fh, fw, _ = f.shape
                rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
                out = face_mesh.process(rgb)
                if out.multi_face_landmarks:
                    lm = out.multi_face_landmarks[0].landmark
                    iris = lm[474:478]
                    ix = int(sum([p.x for p in iris]) / len(iris) * fw)
                    iy = int(sum([p.y for p in iris]) / len(iris) * fh)
                    samples.append((ix, iy))
                    try:
                        v = abs(lm[145].y - lm[159].y) * fh
                        eye_open_samples.append(v)
                    except Exception:
                        pass
                cv2.waitKey(1)

            if samples:
                avg_x = int(sum([s[0] for s in samples]) / len(samples))
                avg_y = int(sum([s[1] for s in samples]) / len(samples))
                src_pts.append([avg_x, avg_y])
                dst_pts.append([sx, sy])

            if eye_open_samples and baseline_eye_open is None:
                baseline_eye_open = float(sum(eye_open_samples) / len(eye_open_samples))

        if len(src_pts) >= 3:
            src = np.array(src_pts, dtype=np.float32)
            dst = np.array(dst_pts, dtype=np.float32)
            try:
                M, inliers = cv2.estimateAffine2D(src, dst)
            except Exception:
                M = None

    calibrate()

    while True:
        _, frame = cam.read()
        if not _:
            print("Kameradan görüntü alınamadı!")
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        output = face_mesh.process(rgb_frame)
        landmark_points = output.multi_face_landmarks
        if landmark_points:
            landmarks = landmark_points[0].landmark
            frame_h, frame_w, _ = frame.shape
            iris = landmarks[474:478]
            ix = int(sum([p.x for p in iris]) / len(iris) * frame_w)
            iy = int(sum([p.y for p in iris]) / len(iris) * frame_h)
            cv2.circle(frame, (ix, iy), 3, (0, 255, 0))

            if M is not None:
                src_pt = np.array([[[ix, iy]]], dtype=np.float32)
                mapped = cv2.transform(src_pt, M)
                tx, ty = mapped[0][0]
            else:
                tx = screen_w * (ix / frame_w)
                ty = screen_h * (iy / frame_h)

            screen_x += (tx - screen_x) * smoothing_alpha
            screen_y += (ty - screen_y) * smoothing_alpha

            screen_x = max(50, min(screen_x, screen_w - 50))
            screen_y = max(50, min(screen_y, screen_h - 50))

            pyautogui.moveTo(int(screen_x), int(screen_y))

            try:
                lv = abs(landmarks[145].y - landmarks[159].y) * frame_h
                cv2.circle(frame, (int(landmarks[145].x*frame_w), int(landmarks[145].y*frame_h)), 3, (0,255,255))
                cv2.circle(frame, (int(landmarks[159].x*frame_w), int(landmarks[159].y*frame_h)), 3, (0,255,255))
                if baseline_eye_open is not None:
                    if lv < baseline_eye_open * 0.55:
                        pyautogui.click()
                        pyautogui.sleep(0.6)
            except Exception:
                pass

        cv2.imshow("Eye control mouse", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            break

    cam.release()
    cv2.destroyAllWindows()


def on_camera_select(camera_var, root):
    selected_text = camera_var.get()
    selected_camera = int(selected_text.split(" ")[1])
    try:
        root.lift()
        root.attributes("-topmost", True)
    except Exception:
        pass

    tracking_thread = threading.Thread(target=start_eye_tracking, args=(selected_camera,))
    tracking_thread.daemon = True
    tracking_thread.start()


cam = None


def start_gui():
    root = tk.Tk()
    root.title("Kamera Seçici - Göz Kontrolü Mouse")
    root.geometry("300x150")
    root.attributes("-topmost", True)

    topmost_var = tk.BooleanVar(value=True)

    def toggle_topmost():
        try:
            root.attributes("-topmost", bool(topmost_var.get()))
        except Exception:
            pass

    def on_exit():
        global cam
        try:
            if 'cam' in globals() and cam is not None:
                cam.release()
        except Exception:
            pass
        try:
            root.destroy()
        except Exception:
            pass

    def on_closing():
        messagebox.showinfo("Bilgi", "Pencereyi kapatmak için lütfen 'Çıkış' butonunu kullanın.")
        return

    available_cameras = get_available_cameras()

    if not available_cameras:
        tk.Label(root, text="Hiç kamera bulunamadı!", fg="red").pack(pady=20)
    else:
        tk.Label(root, text="Kamera Seçin:", font=("Arial", 12)).pack(pady=10)

        camera_var = tk.StringVar()
        camera_var.set(f"Kamera {available_cameras[0]}")

        camera_combo = ttk.Combobox(root, textvariable=camera_var, width=20)
        camera_combo['values'] = [f"Kamera {i}" for i in available_cameras]
        camera_combo['state'] = 'readonly'
        camera_combo.pack(pady=10)

        start_button = tk.Button(root, text="Göz Takibini Başlat", command=lambda: on_camera_select(camera_var, root),
                               bg="green", fg="white", font=("Arial", 10))
        start_button.pack(pady=6)

        top_cb = tk.Checkbutton(root, text="Her zaman üstte", variable=topmost_var, command=toggle_topmost)
        top_cb.pack()

        exit_btn = tk.Button(root, text="Çıkış", command=on_exit, bg="red", fg="white")
        exit_btn.pack(pady=6)

        tk.Label(root, text="Çıkmak için 'q' veya ESC tuşuna basın (kamera penceresi)",
                 font=("Arial", 8), fg="gray").pack(pady=3)

        root.protocol("WM_DELETE_WINDOW", on_closing)

    root.mainloop()
