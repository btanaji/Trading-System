from trading_system.rules.base import Rule
from trading_system.rules.ema_crossover import EmaCrossoverRule

REGISTRY: dict[str, type[Rule]] = {
    "ema_crossover": EmaCrossoverRule,
}


def build_rules(rule_ids: list[str]) -> list[Rule]:
    return [REGISTRY[rid]() for rid in rule_ids]
