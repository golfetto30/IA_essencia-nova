
def validar_usuario_existente(usuario):
    if not usuario:
        raise ValueError("Usuário não encontrado.")

    return True


def validar_veiculo_existente(veiculo):
    if not veiculo:
        raise ValueError("Veículo não encontrado.")

    return True


def validar_veiculo_do_usuario(id_usuario, id_usuario_veiculo):
    if id_usuario != id_usuario_veiculo:
        raise ValueError("Este veículo não pertence ao usuário informado.")

    return True


def validar_destinos(origem, destino):
    if not origem or not str(origem).strip():
        raise ValueError("A origem da viagem é obrigatória.")

    if not destino or not str(destino).strip():
        raise ValueError("O destino da viagem é obrigatório.")

    if origem.strip().lower() == destino.strip().lower():
        raise ValueError("A origem e o destino não podem ser iguais.")

    return True
