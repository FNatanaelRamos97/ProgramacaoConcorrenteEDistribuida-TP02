from PIL import Image
from tkinter import Tk, filedialog
import threading
import time

def converter_para_preto_e_branco_manual():

  try:
    root = Tk()
    root.withdraw()

    caminho_imagem = filedialog.askopenfilename(
      title = "Selecione uma imagem" # Alterar aqui posteriormente
      filetypes = [("Imagens", "*.jpg *.jpeg *.png *.bmp *.gif"), ("Todos os arquivos", "*.*")]
    )

    if not caminho_imagem:
      print("Nenhuma imagem selecionada.")
      return

    imagem = Image.open(caminho_imagem) # Alterar aqui posteriormente
    imagem = imagem.convert("RGB")
    largura, altura = imagem.size

    # SEM THREADS
    imagem_preto_branco = Image.new("L", (largura, altura))

    inicio_sem_threads = time.time()

    for x in range(largura):
      for y in range(altura):
        r, g, b = imagem.getpixel((x, y))
        luminancia = int(0.299 * r + 0.587 * g + 0.114 * b)
        imagem_preto_branco.putpixel((x, y), luminancia)

    fim_sem_threads = time.time()

    # COM THREADS
    imagem_preto_branco = Image.new("L", (largura, altura))
    threads = []
    quantidade_threads = 4
    faixa = altura // quantidade_threads

    def processar_faixa(y_inicio, y_fim):
      for x in range(largura):
        for y in range(y_inicio, y_fim):
          r, g, b = imagem.getpixel((x, y))
          luminancia = int(0.299 * r + 0.587 * g + 0.114 * b)
          imagem_preto_branco.putpixel((x, y), luminancia)

    inicio_com_threades = time.time()

    for i in range(quantidade_threads):
      y_inicio = i * faixa

      if i == quantidade_threads - 1:
        y_fim = altura
      else:
        y_fim = (i + 1) * faixa

      thread = threading.Thread(target=processar_faixa, args=(y_inicio, y_fim))
      threads.append(thread)
      thread.start()

    for thread in threads:
      thread.join()

    fim_com_threads = time.time()

    caminho_saida = filedialog.asksaveasfilename(
        title = "Salvar imagem em preto em branco",
        defaultextension=".jpg",
        filetypes=[(("JPEG", ".*jpg"), ("PNG", "*.png"), ("Todos os arquivos", "*.*"))]
    )

    if not caminho_saida:
      print("Operação de salvamento cancelada.")
      return

    imagem_preto_branco.save(caminho_saida)
    print(f"Imagem convertida com sucesso! Salvo em: {caminho_saida}")
    print(f"Tempo sem threads: {fim_sem_threads - inicio_sem_threads:.4f} segundos")
    print(f"Tempo com threads: {fim_com_threads - inicio_com_threads:.4f} segundos")

  except Exception as e:
    print(f"Erro ao processar a imagem: {e}")

def main():
  converter_para_preto_e_branco_manual()

if __name__ == "__main__":
  converter_para_preto_e_branco_manual()