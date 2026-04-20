"""Budget guard for the complete production agent."""
import time

from fastapi import HTTPException


PRICE_PER_1K_INPUT_TOKENS = 0.00015
PRICE_PER_1K_OUTPUT_TOKENS = 0.0006


class CostGuard:
    def __init__(self, daily_budget_usd: float):
        self.daily_budget_usd = daily_budget_usd
        self._daily_cost = 0.0
        self._cost_reset_day = time.strftime("%Y-%m-%d")

    def _rollover_if_needed(self) -> None:
        today = time.strftime("%Y-%m-%d")
        if today != self._cost_reset_day:
            self._daily_cost = 0.0
            self._cost_reset_day = today

    def check_budget(self) -> None:
        self._rollover_if_needed()
        if self._daily_cost >= self.daily_budget_usd:
            raise HTTPException(503, "Daily budget exhausted. Try tomorrow.")

    def record_usage(self, input_tokens: int, output_tokens: int) -> float:
        self._rollover_if_needed()
        cost = (input_tokens / 1000) * PRICE_PER_1K_INPUT_TOKENS
        cost += (output_tokens / 1000) * PRICE_PER_1K_OUTPUT_TOKENS
        self._daily_cost += cost
        return cost

    @property
    def daily_cost_usd(self) -> float:
        self._rollover_if_needed()
        return self._daily_cost
