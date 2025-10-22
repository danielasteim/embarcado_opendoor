import face_recognition
import cv2
import os

def detect_face(folder="data"):
    #images = [file for file in os.listdir(folder) if file.startswith("frame") and file.endswith(".jpg")]
    images = "daniela.jpeg"
    if not images:
        print("⚠️ Nenhuma imagem encontrada na pasta 'data'.")
        return None

    for img_name in images:
        filepath = os.path.join(folder, img_name)

        # Carrega imagem em formato RGB direto pelo OpenCV
        image_bgr = cv2.imread(filepath)
        if image_bgr is None:
            print(f"❌ Erro ao abrir {img_name}")
            continue

        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

        try:
            localize = face_recognition.face_locations(image_rgb)
        except Exception as e:
            print(f"⚠️ Erro processando {img_name}: {e}")
            continue

        if localize:
            print(f"✅ Rosto detectado em {img_name}")
            for (top, right, bottom, left) in localize:
                cv2.rectangle(image_bgr, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.imshow("Face detected", image_bgr)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            return filepath
        else:
            print(f"😕 Nenhum rosto detectado em {img_name}")

    print("❌ Nenhuma imagem contém rosto.")
    return None


def main():
    caminho = detect_face("data")
    if caminho:
        print(f"✅ Usaremos {caminho} como imagem de referência.")
    else:
        print("❌ Nenhum rosto encontrado nas imagens.")


if __name__ == "__main__":
    main()
