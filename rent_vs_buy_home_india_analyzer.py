"""Rent vs Buy Home India Analyzer

Compare renting versus buying a home in India over 10-20 years, including home-loan EMI, appreciation, rent hikes and opportunity cost of the down payment.
Pure standard-library Python. Run directly for a self-contained demo.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import mean, median

def inr(amount: float) -> str:
    """Format rupees in Indian digit grouping (lakh/crore style)."""
    sign = "-" if amount < 0 else ""
    whole = int(abs(round(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}\u20b9{s}"

def pct(part: float, whole: float) -> float:
    return 0.0 if whole == 0 else part / whole * 100

def bar(value: float, maximum: float, width: int = 28) -> str:
    if maximum <= 0: return ""
    filled = max(0, min(width, round(value / maximum * width)))
    return "#" * filled + "-" * (width - filled)

def growth(start: float, rate_pct: float, periods: int) -> list[float]:
    values, current = [], start
    for _ in range(periods):
        current *= 1 + rate_pct / 100
        values.append(current)
    return values

def emi(principal: float, annual_rate: float, years: int) -> float:
    r, n = annual_rate / 1200, years * 12
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)

@dataclass
class Scenario:
    price: float; down_pct: float; loan_rate: float; loan_years: int
    rent: float; rent_hike: float; appreciation: float; invest_return: float
    def simulate(self, years: int) -> tuple[float, float]:
        down = self.price * self.down_pct / 100
        loan = self.price - down
        monthly_emi = emi(loan, self.loan_rate, self.loan_years)
        balance, home_value = loan, self.price
        renter_fund, rent = down, self.rent
        r_m, i_m = self.loan_rate / 1200, self.invest_return / 1200
        for month in range(years * 12):
            interest = balance * r_m
            balance -= max(0.0, monthly_emi - interest) if month < self.loan_years * 12 else 0
            if month and month % 12 == 0:
                rent *= 1 + self.rent_hike / 100
                home_value *= 1 + self.appreciation / 100
            diff = monthly_emi - rent  # renter invests what buyer pays extra
            renter_fund = renter_fund * (1 + i_m) + max(diff, 0)
        buyer_net = home_value - max(balance, 0)
        return buyer_net, renter_fund

def run_demo() -> list[str]:
    s = Scenario(price=9000000, down_pct=20, loan_rate=8.5, loan_years=20,
                 rent=30000, rent_hike=7, appreciation=6, invest_return=11)
    lines = [f"Home {inr(s.price)} | down {inr(s.price*0.2)} | EMI {inr(emi(s.price*0.8,8.5,20))}/month",
             f"Rent {inr(s.rent)}/month rising {s.rent_hike}%/year", ""]
    breakeven = None
    for years in range(5, 26, 5):
        buyer, renter = s.simulate(years)
        winner = "BUY" if buyer > renter else "RENT"
        lines.append(f"{years:>2} yrs: buyer net {inr(buyer)} vs renter fund {inr(renter)} -> {winner}")
    for years in range(1, 31):
        buyer, renter = s.simulate(years)
        if buyer > renter and breakeven is None:
            breakeven = years
    lines.append(f"Break-even year for buying: {breakeven if breakeven else 'beyond 30'}")
    lines.append("Non-financial factors (stability, freedom) matter too.")
    return lines


def main() -> None:
    print("=" * 64)
    print("Rent vs Buy Home India Analyzer")
    print("=" * 64)
    for line in run_demo():
        print(line)
    print("-" * 64)
    print("Author: Shabd Vyas \u2014 AI Engineer | https://shabdvyas.in")

if __name__ == "__main__":
    main()
