# Number formats for the KPI cards

def format_currency(value):
    return f"{float(value):,.2f}"

def format_number(value):
    return f"{int(value):,}"

def format_score(value):
    return f"{float(value):.2f} / 5"