from PIL import Image
from tkinter import Tk, filedialog
import threading
import time
import os

def selecionar_imagem():
    root = Tk()
    root.withdraw()

    # Mudar em: title = "Selecione uma imagem"
    caminho = filedialog.askopenfilename(
        title = "Selecione uma imagem",
        filetypes = [
            ("Imagens", "*.jpg *.jpeg *.png *.bmp *.gif"),
            ("Todos os arquivos", "*.*")
        ]
    )

    return caminho

def escolher_caminho_saida():
    caminho = filedialog.asksaveasfilename(
        title = "Salvar imagem em preto e branco",
        defaultextension = ".png",
        filetypes = [
            ("PNG", "*.png"),
            ("JPEG", "*.jpg"),
            ("BMP", "*.bmp"),
            ("Todos os arquivos", "*.*")
        ]
    )

    return caminho

def calcular_luminacia(r, g, b):
    return int(0.299 * r + 0.587 * g + 0.114 * b)

def processar_faixa(imagem_original, imagem_final, y_inicio, y_fim):
    largura, _ = imagem_original.size

    for y in range(y_inicio, y_fim):
        for x in range(largura):
            r, g, b = imagem_original.getpixel((x, y))
            luminancia = calcular_luminacia(r, g, b)
            imagem_final.putpixel((x, y), luminancia)

def converter_sem_threads(imagem_original):
    largura, altura = imagem_original.size
    imagem_final = Image.new("L", (largura, altura))

    processar_faixa(imagem_original, imagem_final, 0, altura)

    return imagem_final

def salvar_imagem(imagem, caminho_saida):
    imagem.save(caminho_saida)

    print("Imagem convertida com sucesso!")
    print(f"Imagem salva em: {caminho_saida}")


"""
def converter_com_threads(imagem_original, quantidades_threads=4):
    largura, altura = imagem_original.size()
    imagem_final = Image.new("L", (largura, altura))

    threads = []
    altura_faixa = altura // quantidades_threads

    for i in range(quantidades_threads):
        y_inicio = i * altura_faixa

        if i == quantidades_threads - 1:
            y_fim = altura
        else:
            y_fim = (i + 1) * altura_faixa

        thread = threading.Thread(
            target=processar_faixa, 
            args=(imagem_original, imagem_final, y_inicio, y_fim)
        )

        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return imagem_final
"""

def converter_com_threads(imagem_original, quantidades_threads=4, altura_faixa=1):
    largura, altura = imagem_original.size
    imagem_final = Image.new("L", (largura, altura))

    lock = threading.Lock()
    proxima_faixa = 0

    def trabalhador():
        nonlocal proxima_faixa

        while True:
            with lock:
                y_inicio = proxima_faixa
                proxima_faixa += altura_faixa

            if y_inicio >= altura:
                break

            y_fim = min(y_inicio + altura_faixa, altura)

            processar_faixa(
                imagem_original,
                imagem_final,
                y_inicio,
                y_fim
            )

    threads = []

    for i in range(quantidades_threads):
        thread = threading.Thread(target=trabalhador)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return imagem_final

def main():
  try:
    caminho_imagem = selecionar_imagem()

    if not caminho_imagem:
        print("Nenhuma imagem selecionada")
        return

    imagem_original = Image.open(caminho_imagem).convert("RGB")

    print("Convertendo sem threads...")
    inicio = time.time()
    imagem_sem_threads = converter_sem_threads(imagem_original)
    fim = time.time()
    tempo_sem_threads = fim - inicio

    print(f"Tempo sem threads: {tempo_sem_threads:.4f} segundos")

    print("Convertendo com threads...")
    inicio = time.time()
    imagem_com_threads = converter_com_threads(imagem_original, quantidades_threads=4)
    fim = time.time()
    tempo_com_threads = fim - inicio

    print(f"Tempo com threads: {tempo_com_threads:.4f} segundos")

    caminho_saida = escolher_caminho_saida()

    if not caminho_saida:
        print("Operação de salvamento cancelada.")
        return

    salvar_imagem(imagem_com_threads, caminho_saida)

  except Exception as erro:
    print(f"Erro ao processar a imagem: {erro}")

if __name__ == "__main__":
  main()