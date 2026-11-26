from typing import Dict, List

FEDERACOES = {
    # Federação União/PP
    "UNIÃO": "Federação União/PP",
    "PP": "Federação União/PP",
    # Federação PRD/Solidariedade
    "PRD": "Federação PRD/Solidariedade",
    "SOLIDARIEDADE": "Federação PRD/Solidariedade",
    # Federação PT/PCdoB/PV
    "PT": "Federação PT/PCdoB/PV",
    "PCdoB": "Federação PT/PCdoB/PV",
    "PV": "Federação PT/PCdoB/PV",
    # Federação PSDB/Cidadania
    "PSDB": "Federação PSDB/Cidadania",
    "CIDADANIA": "Federação PSDB/Cidadania",
    # Federação PSOL/Rede
    "PSOL": "Federação PSOL/Rede",
    "REDE": "Federação PSOL/Rede",
}

def obter_bancada(partido: str) -> str:
    return FEDERACOES.get(partido, partido)

DEPUTADOS_RAW = [
    ("Agente Federal Danilo Balas", "PL"),
    ("Alex Madureira", "PL"),
    ("Ana Carolina Serra", "PSDB"),
    ("Ana Perugini", "PT"),
    ("Analice Fernandes", "PSD"),
    ("Atila Jacomussi", "PRD"),
    ("Barros Munhoz", "PSD"),
    ("Bruna Furlan", "REPUBLICANOS"),
    ("Bruno Zambelli", "PL"),
    ("Caio França", "PSB"),
    ("Capitão Mosart", "PL"),
    ("Capitão Telhada", "PP"),
    ("Carla Morando", "PSD"),
    ("Carlos Giannazi", "PSOL"),
    ("Conte Lopes", "PL"),
    ("Coronel Paganotto", "PL"),
    ("Dani Alonso", "PL"),
    ("Danilo Campetti", "REPUBLICANOS"),
    ("Danilo Joan", "PP"),
    ("Débora Camilo", "PSOL"),
    ("Delegada Graciela", "PL"),
    ("Delegado Mesquita", "PP"),
    ("Delegado Olim", "PP"),
    ("Donato", "PT"),
    ("Douglas Garcia", "UNIÃO"),
    ("Dr. Edson da Paiol", "PODE"),
    ("Duda Hidalgo", "PT"),
    ("Ediane Maria", "PSOL"),
    ("Eduarda Campopiano", "PL"),
    ("Eduardo Suplicy", "PT"),
    ("Ely Santos", "REPUBLICANOS"),
    ("Emídio de Souza", "PT"),
    ("Enio Tatto", "PT"),
    ("Fabiana Bolsonaro", "PL"),
    ("Fábio Faria de Sá", "PODE"),
    ("Felipe Sertanejo", "PL"),
    ("Franco Sardelli", "PL"),
    ("Gilmaci Santos", "REPUBLICANOS"),
    ("Giovanni Sanches", "PL"),
    ("Henrique Krigner", "NOVO"),
    ("Isaac Antunes", "PL"),
    ("Itamar Borges", "MDB"),
    ("João Paulo", "PL"),
    ("João Paulo Rillo", "PT"),
    ("Jorge Caruso", "MDB"),
    ("Kaká do Autismo", "PODE"),
    ("Keit Lima", "PSOL"),
    ("Leandro Basson", "PODE"),
    ("Léo Oliveira", "MDB"),
    ("Leonardo Grandini", "PT"),
    ("Letícia Aguiar", "PL"),
    ("Lisboa", "PL"),
    ("Lucas Bove", "PL"),
    ("Luiz Claudio Marcolino", "PT"),
    ("Luiz Fernando T. Ferreira", "PT"),
    ("Luiza Erundina", "PSOL"),
    ("Marcos Damasio", "PL"),
    ("Mariana Conti", "PSOL"),
    ("Marina Bragante", "PSB"),
    ("Marta Costa", "PSD"),
    ("Mauro Bragato", "PSD"),
    ("Monica Seixas do Movimento Pretas", "PSOL"),
    ("Pardini", "PSD"),
    ("Paula da Bancada Feminista", "PSOL"),
    ("Paulo Fiorilo", "PT"),
    ("Paulo Mansur", "PL"),
    ("Profª Camila Godoi", "UNIÃO"),
    ("Professora Bebel", "PT"),
    ("Rafa Minato", "Missão"),
    ("Rafael Saraiva", "UNIÃO"),
    ("Rafael Silva Jr.", "PSD"),
    ("Regina Nunes", "MDB"),
    ("Reinaldo Alguz", "MDB"),
    ("Renata Sene", "REPUBLICANOS"),
    ("Ricardo França", "PODE"),
    ("Ricardo Madalena", "PL"),
    ("Rodrigo Ashiuchi", "PL"),
    ("Rodrigo Mar", "PT"),
    ("Rodrigo Moraes", "PL"),
    ("Rogério Franco", "PL"),
    ("Rogério Lins", "PODE"),
    ("Rogério Nogueira", "PSD"),
    ("Rômulo Fernandes", "PT"),
    ("Sargento Castro", "PP"),
    ("Sebastião Santos", "REPUBLICANOS"),
    ("Sofia Favero", "PSOL"),
    ("Solange Freitas", "UNIÃO"),
    ("Tenente Coimbra", "PL"),
    ("Teonilio Barba", "PT"),
    ("Thainara Faria", "PT"),
    ("Thammy Miranda", "PSD"),
    ("Thiago Auricchio", "PL"),
    ("Thomaz Henrique", "PL"),
    ("Valdomiro Lopes", "PSB"),
]

DEPUTADOS: List[Dict] = [
    {
        "id": idx + 1,
        "nome": nome.strip(),
        "partido": partido.strip(),
        "bancada": obter_bancada(partido.strip()),
    }
    for idx, (nome, partido) in enumerate(DEPUTADOS_RAW)
]

COMISSOES_PERMANENTES: List[Dict] = [
    {"id": "I", "nome": "Comissão de Constituição, Justiça e Redação", "vagas": 13},
    {"id": "II", "nome": "Comissão de Finanças, Orçamento e Planejamento", "vagas": 11},
    {"id": "III", "nome": "Comissão de Saúde", "vagas": 11},
    {"id": "IV", "nome": "Comissão de Educação e Cultura", "vagas": 13},
    {"id": "V", "nome": "Comissão de Assuntos Desportivos", "vagas": 11},
    {"id": "VI", "nome": "Comissão de Assuntos Metropolitanos e Municipais", "vagas": 13},
    {"id": "VII", "nome": "Comissão de Infraestrutura", "vagas": 11},
    {"id": "VIII", "nome": "Comissão de Transportes e Comunicações", "vagas": 13},
    {"id": "IX", "nome": "Comissão de Segurança Pública e Assuntos Penitenciários", "vagas": 11},
    {"id": "X", "nome": "Comissão de Administração Pública e Relações do Trabalho", "vagas": 11},
    {"id": "XI", "nome": "Comissão de Meio Ambiente e Desenvolvimento Sustentável", "vagas": 11},
    {"id": "XII", "nome": "Comissão de Atividades Econômicas", "vagas": 11},
    {"id": "XIII", "nome": "Comissão de Defesa dos Direitos da Pessoa Humana, da Cidadania, da Participação e das Questões Sociais", "vagas": 11},
    {"id": "XIV", "nome": "Comissão de Ciência, Tecnologia, Inovação e Informação", "vagas": 11},
    {"id": "XV", "nome": "Comissão de Fiscalização e Controle", "vagas": 11},
    {"id": "XVI", "nome": "Comissão de Defesa dos Direitos do Consumidor", "vagas": 11},
    {"id": "XVII", "nome": "Comissão de Defesa e dos Direitos das Mulheres", "vagas": 11},
    {"id": "XVIII", "nome": "Comissão de Relações Internacionais", "vagas": 11},
    {"id": "XIX", "nome": "Comissão de Defesa dos Direitos das Pessoas com Deficiência", "vagas": 11},
    {"id": "XX", "nome": "Comissão de Turismo", "vagas": 11},
    {"id": "XXI", "nome": "Comissão de Habitação, Desenvolvimento e Reforma Urbana", "vagas": 11},
]

def calcular_tamanho_bancadas() -> Dict[str, int]:
    contagem: Dict[str, int] = {}
    for dep in DEPUTADOS:
        b = dep["bancada"]
        contagem[b] = contagem.get(b, 0) + 1
    # Ordena da maior bancada para a menor
    return dict(sorted(contagem.items(), key=lambda x: (-x[1], x[0])))