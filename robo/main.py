import sys

if len(sys.argv) > 1:
    comando = sys.argv[1]
else:
    comando = ""

if comando == "config":
    print("Configurando o robo...")
else:
    print("Comando desconhecido")