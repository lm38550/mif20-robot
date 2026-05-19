import cv2
import numpy as np
import os
import time
from Receiver import Receiver

# Variables globales pour stocker les clics
points_cliques = []


def click_event(event, x, y, flags, param):
    global points_cliques
    if event == cv2.EVENT_LBUTTONDOWN:
        points_cliques.append([x, y])
        print(f"Point enregistré : ({x}, {y}) - {len(points_cliques)}/4")


def recuperer_image():
    print("Connexion à la caméra...")
    receiver = Receiver(ip="", port=8080)
    receiver.start()

    frame = None
    while frame is None:
        frame = receiver.get_last_frame()
        time.sleep(0.1)

    receiver.stop()
    print("Image capturée avec succès !")
    return frame


def calibrer_camera(nom_fenetre, image, pts_dst_cm):
    global points_cliques
    points_cliques = []  # On réinitialise pour cette caméra

    cv2.imshow(nom_fenetre, image)
    cv2.setMouseCallback(nom_fenetre, click_event)

    print(f"\n--- CALIBRATION {nom_fenetre} ---")
    print("Clique sur les 4 coins de la zone visible dans cet ordre PRÉCIS :")
    print("1. Haut-Gauche")
    print("2. Haut-Droite")
    print("3. Bas-Droite")
    print("4. Bas-Gauche")

    # On attend tant qu'on n'a pas 4 points
    while len(points_cliques) < 4:
        cv2.waitKey(10)

    cv2.destroyWindow(nom_fenetre)

    # Calcul de la matrice d'homographie
    pts_src_pixels = np.array(points_cliques, dtype="float32")
    pts_dst_cm = np.array(pts_dst_cm, dtype="float32")

    matrice = cv2.getPerspectiveTransform(pts_src_pixels, pts_dst_cm)
    return matrice


if __name__ == "__main__":
    # 1. On récupère la frame globale
    frame = recuperer_image()
    mid = frame.shape[0] // 2
    top_frame = frame[:mid, :]
    bottom_frame = frame[mid:, :]

    # 2. Définition des coordonnées réelles en cm (Terrain 301x390)
    # RAPPEL : Le (0,0) est tout en haut à gauche du terrain
    pts_dst_up = [
        [0, 0],  # Haut-Gauche
        [301, 0],  # Haut-Droite
        [301, 195],  # Bas-Droite (milieu du terrain)
        [0, 195]  # Bas-Gauche (milieu du terrain)
    ]

    pts_dst_down = [
        [0, 195],  # Haut-Gauche (ligne du milieu)
        [301, 195],  # Haut-Droite (ligne du milieu)
        [301, 390],  # Bas-Droite (tout en bas du terrain)
        [0, 390]  # Bas-Gauche (tout en bas du terrain)
    ]

    # 3. Processus de clic
    VM_upcam = calibrer_camera("Camera HAUT (UpCam)", top_frame, pts_dst_up)
    VM_downcam = calibrer_camera("Camera BAS (DownCam)", bottom_frame, pts_dst_down)

    # 4. Création du dossier et Sauvegarde
    if not os.path.exists("../data"):
        os.makedirs("../data")

    chemin_sauvegarde = "../data/matrices_calibration.npz"
    np.savez(chemin_sauvegarde, VM_upcam=VM_upcam, VM_downcam=VM_downcam)

    print(f"\nLes matrices sont sauvegardées dans '{chemin_sauvegarde}'.")