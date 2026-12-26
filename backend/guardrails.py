from dataclasses import dataclass

@dataclass
class GuardrailResult:
    allowed: bool
    reason: str | None = None

def validate_dish(user, dish) -> GuardrailResult:
    diet = (user.diet or "").lower()
    # Unknown dietary classification fails closed for restrictive profiles.
    if diet in {"veg", "vegetarian", "jain"} and dish.is_veg is not True:
        return GuardrailResult(False, "diet classification is not verified vegetarian")
    if diet == "jain" and dish.is_jain_friendly is not True:
        return GuardrailResult(False, "dish is not explicitly marked Jain-friendly")
    if diet == "eggetarian":
        # Do not infer egg content from dish names. If source data cannot distinguish
        # egg from meat, allow only explicitly vegetarian dishes.
        if dish.is_veg is not True and dish.contains_egg is not True:
            return GuardrailResult(False, "non-veg dish cannot be verified as egg-only")
    if diet == "nonveg":
        pass
    known_allergens = dish.allergens
    if user.allergens:
        if known_allergens is None:
            return GuardrailResult(False, "allergen data is unavailable")
        blocked = {str(x).strip().casefold() for x in user.allergens}
        found = blocked.intersection({str(x).strip().casefold() for x in known_allergens})
        if found:
            return GuardrailResult(False, "contains " + ", ".join(sorted(found)))
    return GuardrailResult(True)

def validate_cart(user, items, total: int, restaurant_open: bool) -> GuardrailResult:
    if not restaurant_open:
        return GuardrailResult(False, "restaurant is closed")
    for dish, quantity in items:
        result = validate_dish(user, dish)
        if not result.allowed:
            return result
        if quantity < 1:
            return GuardrailResult(False, "quantity must be at least one")
    if total > user.budget:
        # Profile budget is a preference, not a hard rejection; the separate
        # high-value consent rule is enforced at place_order for totals > ₹2,000.
        return GuardrailResult(True, "over_profile_budget")
    return GuardrailResult(True)
