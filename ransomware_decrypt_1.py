# ============================================================
# RANSOMWARE EDUCACIONAL - MÓDULO DE DESCRIPTOGRAFIA
# ============================================================
# Este script é a "prova de conceito" da recuperação:
#   1. Carrega a chave salva em chave.key
#   2. Encontra todos os arquivos .locked na pasta alvo
#   3. Descriptografa cada um
#   4. Remove a extensão .locked
#   5. Remove a nota de resgate (opcional)
#
# ============================================================

import os
from cryptography.fernet import Fernet, InvalidToken


# ============================================================
# 1) CARREGAR A CHAVE SALVA
# ============================================================
def carregar_chave(caminho_chave="chave.key"):
    """
    Lê a chave do arquivo e retorna um objeto Fernet.
    Se a chave não existir, a descriptografia é impossível.
    """
    if not os.path.exists(caminho_chave):
        raise FileNotFoundError(
            f"Chave não encontrada em '{caminho_chave}'. "
            "Sem a chave não é possível descriptografar."
        )

    with open(caminho_chave, "rb") as arquivo_chave:
        chave = arquivo_chave.read()

    print(f"[+] Chave carregada de: {caminho_chave}")
    return Fernet(chave)


# ============================================================
# 2) ENCONTRAR ARQUIVOS CRIPTOGRAFADOS
# ============================================================
def encontrar_arquivos_criptografados(diretorio_alvo):
    """
    Percorre recursivamente o diretório e retorna apenas
    arquivos com extensão .locked.
    """
    arquivos = []

    for raiz, _, nomes in os.walk(diretorio_alvo):
        for nome in nomes:
            if nome.endswith(".locked"):
                arquivos.append(os.path.join(raiz, nome))

    return arquivos


# ============================================================
# 3) DESCRIPTOGRAFAR UM ÚNICO ARQUIVO
# ============================================================
def descriptografar_arquivo(caminho_arquivo, fernet):
    """
    Lê o conteúdo cifrado, decifra com a chave e restaura o
    arquivo original (removendo a extensão .locked).

    Se a chave estiver errada, Fernet lança InvalidToken.
    """
    try:
        # Lê o conteúdo cifrado
        with open(caminho_arquivo, "rb") as f:
            conteudo_cifrado = f.read()

        # Decifra (valida HMAC internamente)
        conteudo_original = fernet.decrypt(conteudo_cifrado)

        # Remove a extensão .locked para obter o nome original
        caminho_original = caminho_arquivo[:-len(".locked")]

        # Grava o conteúdo original de volta
        with open(caminho_original, "wb") as f:
            f.write(conteudo_original)

        # Remove o arquivo cifrado
        os.remove(caminho_arquivo)

        print(f"[+] Restaurado: {caminho_original}")

    except InvalidToken:
        print(f"[!] Chave inválida para {caminho_arquivo} (HMAC falhou).")
    except Exception as e:
        print(f"[!] Falha ao restaurar {caminho_arquivo}: {e}")


# ============================================================
# 4) LIMPAR A NOTA DE RESGATE (OPCIONAL)
# ============================================================
def remover_nota_resgate(caminho="LEIA-ME_RESGATE.txt"):
    """
    Remove a nota de resgate gerada pelo ransomware.
    Mantido simples e isolado para fins didáticos.
    """
    if os.path.exists(caminho):
        os.remove(caminho)
        print(f"[+] Nota de resgate removida: {caminho}")


# ============================================================
# 5) EXECUÇÃO PRINCIPAL
# ============================================================
def main():
    diretorio_alvo = "alvo"

    # 1. Carrega a chave
    try:
        fernet = carregar_chave("chave.key")
    except FileNotFoundError as e:
        print(f"[!] {e}")
        return

    # 2. Encontra arquivos cifrados
    arquivos = encontrar_arquivos_criptografados(diretorio_alvo)
    print(f"[+] {len(arquivos)} arquivo(s) .locked encontrado(s).")

    if not arquivos:
        print("[i] Nada para descriptografar.")
        return

    # 3. Descriptografa cada um
    for arquivo in arquivos:
        descriptografar_arquivo(arquivo, fernet)

    # 4. Remove a nota de resgate
    remover_nota_resgate()

    print("\n[+] Processo de descriptografia concluído.")


if __name__ == "__main__":
    main()