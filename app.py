import math
import streamlit as st

st.set_page_config(page_title="Scientific Calculator", page_icon="🧮", layout="centered")

# Initialize persistent session state
if "expr" not in st.session_state:
    st.session_state.expr = ""
if "ans" not in st.session_state:
    st.session_state.ans = 0.0
if "use_degrees" not in st.session_state:
    st.session_state.use_degrees = True
if "history" not in st.session_state:
    st.session_state.history = []
if "error_msg" not in st.session_state:
    st.session_state.error_msg = ""


def safe_fact(x):
    if x < 0 or not float(x).is_integer():
        raise ValueError("Factorial requires a non-negative integer.")
    return math.factorial(int(x))


def evaluate():
    raw_expr = st.session_state.expr.strip()
    if not raw_expr:
        return
    try:
        if st.session_state.use_degrees:
            to_rad = math.radians
            from_rad = math.degrees
        else:
            to_rad = lambda x: x
            from_rad = lambda x: x

        safe_env = {
            # Standard & inverse trigonometry
            "sin": lambda x: math.sin(to_rad(x)),
            "cos": lambda x: math.cos(to_rad(x)),
            "tan": lambda x: math.tan(to_rad(x)),
            "asin": lambda x: from_rad(math.asin(x)),
            "acos": lambda x: from_rad(math.acos(x)),
            "atan": lambda x: from_rad(math.atan(x)),
            # Hyperbolic functions
            "sinh": math.sinh,
            "cosh": math.cosh,
            "tanh": math.tanh,
            # Roots, logs, powers, and helpers
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
            "log": math.log10,
            "ln": math.log,
            "exp": math.exp,
            "abs": abs,
            "fact": safe_fact,
            "round": round,
            # Constants & last answer
            "pi": math.pi,
            "e": math.e,
            "Ans": st.session_state.ans,
        }

        parsed = raw_expr.replace("^", "**").replace("π", "pi")
        result = eval(parsed, {"__builtins__": None}, safe_env)

        formatted = f"{result:.10g}" if isinstance(result, (int, float)) else str(result)
        st.session_state.ans = result
        st.session_state.history.insert(0, f"{raw_expr} = {formatted}")
        st.session_state.history = st.session_state.history[:15] # Keep last 15
        st.session_state.expr = formatted
        st.session_state.error_msg = ""
    except Exception as err:
        st.session_state.error_msg = f"Calculation error: {err}"


def press(label):
    st.session_state.error_msg = ""

    if label == "C":
        st.session_state.expr = ""
    elif label == "⌫":
        st.session_state.expr = st.session_state.expr[:-1]
    elif label in ("DEG", "RAD"):
        st.session_state.use_degrees = not st.session_state.use_degrees
    elif label == "=":
        evaluate()
    else:
        token_map = {
            "sin": "sin(", "cos": "cos(", "tan": "tan(",
            "asin": "asin(", "acos": "acos(", "atan": "atan(",
            "sinh": "sinh(", "cosh": "cosh(", "tanh": "tanh(",
            "log": "log(", "ln": "ln(", "eˣ": "exp(",
            "√": "sqrt(", "∛": "cbrt(", "n!": "fact(",
            "abs": "abs(", "x²": "^2", "xʸ": "^",
            "1/x": "1/(", "π": "pi",
        }
        st.session_state.expr += token_map.get(label, label)


st.title("Scientific Calculator")
mode_label = "DEG" if st.session_state.use_degrees else "RAD"

# Editable display: you can type complex formulas directly and press Enter
st.text_input(
    "Expression",
    key="expr",
    placeholder="Type or click, e.g. sin(30)^2 + cos(30)^2",
    on_change=evaluate,
    label_visibility="collapsed",
)

if st.session_state.error_msg:
    st.error(st.session_state.error_msg)

rows = [
    [mode_label, "Ans", "(", ")", "C", "⌫"],
    ["sin", "cos", "tan", "asin", "acos", "atan"],
    ["sinh", "cosh", "tanh", "log", "ln", "eˣ"],
    ["√", "∛", "x²", "xʸ", "1/x", "n!"],
    ["7", "8", "9", "/", "%", "π"],
    ["4", "5", "6", "*", "abs", "e"],
    ["1", "2", "3", "-", "+", "="],
    ["0", ".", "00"],
]

for r_idx, row in enumerate(rows):
    cols = st.columns(6 if len(row) == 6 else [2, 2, 2])
    for c_idx, label in enumerate(row):
        cols[c_idx].button(
            label,
            key=f"btn_{r_idx}_{c_idx}",
            on_click=press,
            args=(label,),
            use_container_width=True,
        )

# Persistent History Panel
if st.session_state.history:
    st.divider()
    col_h1, col_h2 = st.columns([4, 1])
    col_h1.subheader("History")
    if col_h2.button("Clear", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    for item in st.session_state.history:
        st.code(item, language=None)