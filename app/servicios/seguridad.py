"""Utilidades para proteger las contraseñas de las cuentas."""

import hashlib
import hmac
import secrets

ITERACIONES = 600_000
TAMANO_SAL = 16
ALGORITMO = "pbkdf2_sha256"


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA-256 con una sal aleatoria."""

    sal = secrets.token_bytes(TAMANO_SAL)
    derivado = hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, ITERACIONES)
    return f"{ALGORITMO}${ITERACIONES}${sal.hex()}${derivado.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña contra un hash PBKDF2 almacenado."""

    try:
        algoritmo, iteraciones_texto, sal_texto, hash_texto = hash_guardado.split("$")
        iteraciones = int(iteraciones_texto)
        sal = bytes.fromhex(sal_texto)
        hash_esperado = bytes.fromhex(hash_texto)
    except ValueError:
        return False

    if algoritmo != ALGORITMO or iteraciones <= 0 or len(sal) != TAMANO_SAL:
        return False

    hash_calculado = hashlib.pbkdf2_hmac(
        "sha256", contrasena.encode("utf-8"), sal, iteraciones
    )
    return hmac.compare_digest(hash_calculado, hash_esperado)
