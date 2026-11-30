from decimal import Decimal


def calcular_subtotal(preco_unitario, quantidade):
    preco = Decimal(str(preco_unitario))
    quantidade = int(quantidade)

    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    if preco < 0:
        raise ValueError("O preço não pode ser negativo.")

    return round(preco * quantidade, 2)


def validar_estoque(estoque, quantidade):
    estoque = int(estoque)
    quantidade = int(quantidade)

    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")

    if estoque < quantidade:
        raise ValueError("Estoque insuficiente.")

    return True


def calcular_total_itens(itens):
    total = Decimal("0.00")

    for item in itens:
        subtotal = Decimal(str(item["subtotal"]))
        total += subtotal

    return round(total, 2)


def validar_venda_aberta(status_venda):
    if status_venda != "aberta":
        raise ValueError("Esta venda não está aberta.")

    return True


def validar_produto_ativo(status):
    if not status:
        raise ValueError("Este produto está inativo.")

    return True
