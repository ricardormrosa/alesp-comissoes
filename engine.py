from typing import Dict, List, Tuple
from data import DEPUTADOS, calcular_tamanho_bancadas

def calcular_proporcionalidade_art26(tamanho_comissao: int) -> Dict:
    """
    Aplica o Artigo 26 do Regimento Interno da ALESP:
    - § 1º: Quociente = 94 / tamanho_comissao; Vagas garantidas = int(bancada / quociente)
    - § 2º: Concorrem às vagas restantes (por acordo) os partidos com resto >= 1/4 do quociente
            OU partidos ainda não representados.
    """
    total_casa = len(DEPUTADOS)  # 94
    bancadas = calcular_tamanho_bancadas()
    quociente = total_casa / tamanho_comissao
    um_quarto_quociente = quociente / 4.0

    detalhes_bancadas = {}
    vagas_garantidas = {}
    aptos_acordo = []

    for bancada, qtd_deps in bancadas.items():
        vagas_inteiras = int(qtd_deps // quociente)
        resto_parlamentares = qtd_deps - (vagas_inteiras * quociente)
        fracao_quociente = resto_parlamentares / quociente

        vagas_garantidas[bancada] = vagas_inteiras

        sem_vaga = vagas_inteiras == 0
        atingiu_quarto = resto_parlamentares >= um_quarto_quociente
        apto = sem_vaga or atingiu_quarto

        if apto:
            aptos_acordo.append(bancada)

        detalhes_bancadas[bancada] = {
            "deputados": qtd_deps,
            "vagas_garantidas": vagas_inteiras,
            "resto_deputados": round(resto_parlamentares, 4),
            "fracao_quociente": round(fracao_quociente, 4),
            "apto_acordo": apto,
            "motivo_acordo": (
                "Sem representação inicial"
                if sem_vaga
                else ("Resto >= 1/4 do quociente" if atingiu_quarto else "Não atinge 1/4")
            ),
        }

    total_garantidas = sum(vagas_garantidas.values())
    vagas_para_acordo = tamanho_comissao - total_garantidas

    return {
        "tamanho_comissao": tamanho_comissao,
        "quociente": round(quociente, 4),
        "um_quarto_quociente": round(um_quarto_quociente, 4),
        "total_garantidas": total_garantidas,
        "vagas_para_acordo": vagas_para_acordo,
        "vagas_garantidas": vagas_garantidas,
        "aptos_acordo": aptos_acordo,
        "detalhes": detalhes_bancadas,
    }

def listar_deputados_da_bancada(bancada: str) -> List[Dict]:
    """Retorna apenas os deputados pertencentes à bancada/federação da vaga."""
    return [d for d in DEPUTADOS if d["bancada"] == bancada]