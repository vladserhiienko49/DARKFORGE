#!/usr/bin/env python3
"""Знімає з фото маски (волосся, шкіра, очі...) і 478 точок обличчя.

    python analyze.py photo.jpg models_dir work_dir

models_dir: файли jonathandinu/face-parsing та face_landmarker.task
(litert-community/MediaPipe-FaceLandmarker) з huggingface.co.
"""
import sys

import cv2
import mediapipe as mp
import numpy as np
import torch
from mediapipe.tasks.python import BaseOptions, vision
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

photo, models, work = sys.argv[1:4]
im = cv2.cvtColor(cv2.imread(photo), cv2.COLOR_BGR2RGB)
h, w = im.shape[:2]

proc = SegformerImageProcessor.from_pretrained(models)
net = SegformerForSemanticSegmentation.from_pretrained(models).eval()
with torch.no_grad():
    logits = net(**proc(images=im, return_tensors='pt')).logits
logits = torch.nn.functional.interpolate(logits, size=(h, w), mode='bilinear', align_corners=False)
np.save(f'{work}/parse.npy', logits.argmax(1)[0].numpy().astype(np.uint8))

det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=f'{models}/face_landmarker.task'), num_faces=1))
res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=im))
if not res.face_landmarks:
    sys.exit('обличчя не знайдено')
np.save(f'{work}/landmarks.npy', np.array([[p.x * w, p.y * h, p.z * w] for p in res.face_landmarks[0]]))
det.close()
print('OK')
