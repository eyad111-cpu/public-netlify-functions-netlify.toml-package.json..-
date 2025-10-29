from flask import Flask, render_template, request, jsonify
import re
import hashlib
import requests

app = Flask(__name__)

COMMON_PASSWORDS = ['password', '123456', '12345678', 'qwerty', 'abc123', '111111']

def is_password_pwned(password):
    sha1 = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
    prefix = sha1[:5]
    suffix = sha1[5:]
    url = f"https://api.pwnedpasswords.com/range/{prefix}"

    res = requests.get(url)
    if res.status_code != 200:
        return False

    hashes = (line.split(':') for line in res.text.splitlines())
    return any(h_suffix == suffix for h_suffix, _ in hashes)

def check_password_strength(password):
    suggestions = []
    score = 0

    if len(password) >= 12:
        score += 2
    elif len(password) >= 8:
        score += 1
    else:
        suggestions.append("اجعل كلمة المرور أطول / Make the password longer.")

    if re.search(r'[A-Z]', password):
        score += 1
    else:
        suggestions.append("استخدم حرفًا كبيرًا / Use an uppercase letter.")

    if re.search(r'[a-z]', password):
        score += 1
    else:
        suggestions.append("استخدم حرفًا صغيرًا / Use a lowercase letter.")

    if re.search(r'\d', password):
        score += 1
    else:
        suggestions.append("استخدم رقمًا / Use a number.")

    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 1
    else:
        suggestions.append("استخدم رمزًا خاصًا / Use a special character.")

    if password.lower() in COMMON_PASSWORDS:
        suggestions.append("كلمة مرور شائعة جدًا / Very common password.")
        score = min(score, 2)

    if is_password_pwned(password):
        suggestions.append("تم تسريب كلمة المرور مسبقًا / Password has been leaked before.")
        score = min(score, 2)

    if score >= 6:
        strength = "قوية / Strong"
    elif score >= 3:
        strength = "متوسطة / Medium"
    else:
        strength = "ضعيفة / Weak"

    return strength, suggestions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/check', methods=['POST'])
def check():
    data = request.json
    password = data.get('password', '')
    strength, suggestions = check_password_strength(password)
    return jsonify({'strength': strength, 'suggestions': suggestions})

if __name__ == '__main__':
    app.run(debug=True)
