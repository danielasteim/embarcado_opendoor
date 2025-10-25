import cv2 # works the camera
import time
import os
import face_recognition
# import RPi.GPIO as GPIO
from PIL import Image

def capture_face():
    os.makedirs("data", exist_ok=True)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Not possible to access camera")
        return 
    
    for i in range(3):
        time.sleep(2)
        ret, frame = cap.read()
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        filename = f"data/frame{i}.jpg"
        cv2.imwrite(filename, cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
        
    if not ret:
        print("Frame not captured")

    cap.release()
    cv2.destroyAllWindows()
    
    return frame



    images = [file for file in os.listdir(folder) if file.startswith("frame") and file.lower().endswith((".jpg", ".jpeg", ".png"))]
    
    if not images:
        print("Nenhum frame encontrado na pasta.")
        return False
    
    for img_name in images:
        filepath = os.path.join(folder, img_name)
        print(f"\nVerificando imagem: {filepath}")

        try:            
            image = face_recognition.load_image_file(filepath)
            localize = face_recognition.face_locations(image)
        except Exception as e:
            print(f"Erro ao processar {img_name}: {e}")
            continue

        if localize:
            print(f"Rosto detectado em {img_name}")

            # Mostra imagem com o retângulo
            img_cv = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            for (top, right, bottom, left) in localize:
                cv2.rectangle(img_cv, (left, top), (right, bottom), (0, 255, 0), 2)

            cv2.imshow("Rosto detectado", img_cv)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

            return True
        else:
            print("Nenhum rosto localizado.")
            return False

    print("Nenhuma das imagens contém rosto.")
    return False

def detect_and_compare(captured_folder="data", ref_folder="data/Faces"):
    # Busca os frames capturados
    captured_images = [
        file for file in os.listdir(captured_folder)
        if file.startswith("frame") and file.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    if not captured_images:
        print("ERR: Nenhum frame encontrado na pasta.")
        return False

    # Carrega pessoas cadastradas
    ref_images = [
        file for file in os.listdir(ref_folder)
        if file.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    if not ref_images:
        print("ERR : Nenhuma pessoa cadastrada em data/Faces.")
        return False

    # Carrega e codifica as pessoas cadastradas
    known_encodings = []
    known_names = []

    for ref_name in ref_images:
        ref_path = os.path.join(ref_folder, ref_name)
        ref_image = face_recognition.load_image_file(ref_path)
        ref_encodings = face_recognition.face_encodings(ref_image)

        if ref_encodings:
            known_encodings.append(ref_encodings[0])
            known_names.append(os.path.splitext(ref_name)[0])
        else:
            print(f"ERR: Nenhum rosto detectado em {ref_name}")

    if not known_encodings:
        print("ERR: Nenhum rosto válido encontrado nas imagens de referência.")
        return False

    # Compara com os frames e tenta reconhecer
    for img_name in captured_images:
        frame_path = os.path.join(captured_folder, img_name)

        frame = face_recognition.load_image_file(frame_path)
        face_locations = face_recognition.face_locations(frame)
        face_encodings = face_recognition.face_encodings(frame, face_locations)

        if not face_encodings:
            continue

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            face_distances = face_recognition.face_distance(known_encodings, face_encoding)

            best_match_index = face_distances.argmin()
            if matches[best_match_index]:
                name = known_names[best_match_index]
                print(f"OK : Pessoa reconhecida: {name}")

                # Desenha o retângulo - COMENTAR DEPOIS
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.rectangle(frame_bgr, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame_bgr, name, (left, top - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                cv2.imshow("Reconhecido", frame_bgr)
                cv2.waitKey(0)

                cv2.destroyAllWindows()
                return True

        print("ERR: Nenhum rosto reconhecido neste frame.")

    print("ERR: Nenhuma correspondência encontrada.")
    return False

def main_teste():
    print("IMULAÇÃO DE RECONHECIMENTO FACIAL\n")

    while True:
        acao = input("Pressione [ENTER] para simular o botão ou 'q' para sair: ").strip().lower()
        if acao == "q":
            print("Encerrando simulação.")
            break

        print("\nBotão simulado pressionado!")
        frame = capture_face()
        detected = detect_and_compare("data", "data/Faces")

        if detected:
            print("Rosto reconhecido — acesso liberado.\n")
        else:
            print("Rosto não reconhecido — acesso negado.\n")

def main_pi():
    print("SISTEMA DE RECONHECIMENTO FACIAL ATIVO")
    print("Aguardando pressionar o botao fisico...\n")

    # === Configuração dos pinos ===
    LED_VERDE = 17   # GPIO17 (pino físico 11)
    LED_VERMELHO = 27  # GPIO27 (pino físico 13)
    BOTAO = 22        # GPIO22 (pino físico 15)

    GPIO.setmode(GPIO.BCM)  # usa numeração GPIO, não física
    GPIO.setup(LED_VERDE, GPIO.OUT)
    GPIO.setup(LED_VERMELHO, GPIO.OUT)
    GPIO.setup(BOTAO, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    try:
        while True:
            GPIO.output(LED_VERDE, GPIO.LOW)
            GPIO.output(LED_VERMELHO, GPIO.HIGH)

            if GPIO.input(BOTAO) == GPIO.HIGH:
                print("➡️  Botão físico pressionado!")
                time.sleep(0.2)  # debounce
                while GPIO.input(BOTAO) == GPIO.HIGH:
                    pass  # espera o botão ser solto

                frame = capture_face()
                detected = detect_and_compare("data", "data/Faces")

                if detected:
                    GPIO.output(LED_VERDE, GPIO.HIGH)
                    GPIO.output(LED_VERMELHO, GPIO.LOW)
                    print("Rosto reconhecido — porta destrancada.\n")
                else:
                    GPIO.output(LED_VERDE, GPIO.LOW)
                    GPIO.output(LED_VERMELHO, GPIO.HIGH)
                    print("Rosto nao reconhecido — acesso negado.\n")

                time.sleep(2)

    except KeyboardInterrupt:
        print("\nEncerrando sistema...")

    finally:
        GPIO.cleanup()

   
if __name__ == "__main__":
    main_teste()
    # main_pi()