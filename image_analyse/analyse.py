import cv2
import math
 
im = cv2.imread("data/img_1_simu.jpeg")

def average_pos(lc) :
    x = 0
    y = 0
    for i in lc :
        x = x + i[0]
        y = y + i[1]
    x = x // len(lc)
    y = y // len(lc)
    return (x,y)

def calcul_balle_pos() :
    liste_co = []

    for x in range(0,im.shape[0],5):
        for y in range(0,im.shape[1],5):
            
            if im[x,y][0] <= 80 and im[x,y][1] <= 80 and im[x,y][2] >= 170:
                liste_co.append((x,y))
                print("Balle rouge en coordonée : ", y, "; ", x)
                
            if im[x,y][0] >= 120 and im[x,y][1] <= 80 and im[x,y][2] <= 80:
                liste_co.append((x,y))
                print("Balle blue en coordonée : ", y, "; ", x)

    pos = average_pos(liste_co)
    print(pos)
    return pos
    
def calcul_robot_pos() :
    liste_co_centre = []
    liste_co_axe = []

    for x in range(0,im.shape[0],5):
        for y in range(0,im.shape[1],5):
            
            if im[x,y][0] <= 80 and im[x,y][1] >= 150 and im[x,y][2] >= 150:
                liste_co_centre.append((x,y))
                print("Centre robot jaune en coordonée : ", y, "; ", x)
            
            if im[x,y][0] <= 80 and im[x,y][1] >= 150 and im[x,y][2] <= 80:
                liste_co_axe.append((x,y))
                print("Axe robot vert en coordonée : ", y, "; ", x)

    pos_centre = average_pos(liste_co_centre)
    pos_axe = average_pos(liste_co_axe)
    print(pos_centre)
    print(pos_axe)
    pos = ((pos_centre[0]-pos_axe[0]), (pos_centre[1]-pos_axe[1]))
    print(pos)
    return pos_centre, pos_axe

def calcul_angle_robot_balle() :

    pos_balle = calcul_balle_pos()
    pos_robot_centre, pos_robot_axe = calcul_robot_pos()

    # Vecteur direction robot (centre -> axe)
    v1 = (pos_robot_axe[0] - pos_robot_centre[0],
          pos_robot_axe[1] - pos_robot_centre[1])

    # Vecteur vers la balle (centre -> balle)
    v2 = (pos_balle[0] - pos_robot_centre[0],
          pos_balle[1] - pos_robot_centre[1])

    # Produit scalaire
    dot = v1[0] * v2[0] + v1[1] * v2[1]

    # Normes
    norm_v1 = math.sqrt(v1[0]**2 + v1[1]**2)
    norm_v2 = math.sqrt(v2[0]**2 + v2[1]**2)

    # Éviter division par zéro
    if norm_v1 == 0 or norm_v2 == 0:
        return None

    # Calcul de l'angle en radians puis en degrés
    angle_rad = math.acos(dot / (norm_v1 * norm_v2))
    angle_deg = math.degrees(angle_rad)

    print("Angle (degrés) :", angle_deg)
    return angle_deg

    
calcul_balle_pos()
calcul_robot_pos()
calcul_angle_robot_balle()