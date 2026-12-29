from src.agents.budget_agent import default_style, estimate_budget
from src.agents.rewards_agent import build_rewards_summary
from src.models.itinerary import Activity, ActivityCategory, Day, Itinerary, TimeSlotName
from src.models.validation import IssueCategory, IssueSeverity, ValidationIssue, ValidationReport


def _itinerary(*categories, cost=100.0):
    day = Day(day_number=1)
    for i, category in enumerate(categories):
        day.slot(TimeSlotName.MORNING).append(
            Activity(id=f"a{i}", title=f"Stop {i}", category=category, estimated_cost=cost)
        )
    return Itinerary(itinerary_id="t", destination="Jaipur", duration_days=1, travelers_count=2, days=[day])


def test_meals_and_local_transport_are_never_zero():
    budget = estimate_budget(_itinerary(ActivityCategory.ATTRACTION), 2, None, "INR")
    assert budget.food == 2400
    assert budget.local_transport == 1200


def test_listed_meals_above_the_daily_estimate_are_not_counted_twice():
    budget = estimate_budget(_itinerary(ActivityCategory.FOOD, cost=2000.0), 2, None, "INR")
    assert budget.food == 4000


def test_estimates_are_converted_to_the_chosen_currency():
    budget = estimate_budget(_itinerary(ActivityCategory.ATTRACTION, cost=10.0), 2, None, "USD")
    assert round(budget.flights) == round(2 * 12000 / 92)
    assert budget.activities == 20  # already in the trip currency


def test_no_foreign_exchange_saving_is_claimed():
    budget = estimate_budget(_itinerary(ActivityCategory.ATTRACTION), 2, None, "INR")
    forex = [r for r in build_rewards_summary(budget).recommendations if r.category.startswith("Forex")]
    assert forex[0].estimated_savings == 0


def test_no_replan_when_only_fixed_costs_break_the_budget():
    overflow = ValidationIssue(category=IssueCategory.BUDGET_OVERFLOW, severity=IssueSeverity.CRITICAL, message="x")
    assert ValidationReport(is_valid=False, issues=[overflow]).needs_replan()
    assert not ValidationReport(is_valid=False, issues=[overflow], budget_unfixable=True).needs_replan()


def test_a_tight_budget_with_no_style_uses_budget_prices():
    assert default_style(20000, 3, 2, "INR") == "budget"
    assert default_style(200, 3, 2, "USD") == "budget"
    assert default_style(200000, 3, 2, "INR") == "standard"
    assert default_style(None, 3, 2, "INR") == "standard"
