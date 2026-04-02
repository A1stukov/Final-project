from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import uuid
from werkzeug.utils import secure_filename
import requests




app=Flask(__name__)

connection = sqlite3.connect( "portfolios.db",check_same_thread=False)
cursor=connection.cursor()


@app.route('/portfolio/<uuid>')
def view_portfolio(uuid):
    portfolio=cursor.execute('SELECT * FROM portfolio Where uuid=?',(uuid,)).fetchone()
    if not portfolio:
        return "Портфолио не найдено",404
    portfolio={"id":portfolio[0],"uuid":portfolio[1],"name":portfolio[2],"bio":portfolio[3],"github":portfolio[4],"telegram":portfolio[5],"avatar":portfolio[6],"skills":portfolio[7]}#s
    skills_str=portfolio["skills"]
    skill = [s.strip() for s in skills_str.split(',') if s.strip()]
    github_username = portfolio["github"]
    projects=[]
    link = f" https://api.github.com/users/{github_username}/repos"
    try:
        if github_username:
            github_response = requests.get(link)
            if github_response.ok:
                response = github_response.json()  # for project in response[:6]
                for project in response[:6]:
                    projects.append({"title": project['title'],"description": project['description'],"link": project['link']})


    except:
        pass




    tool_icons = {
        "Python": "🐍", "Flask": "🌶", "HTML": "📄", "CSS": "🎨",
        "HTML/CSS": "🖌️", "Git": "🔧", "GitHub": "🐙", "Telegram": "✈️",
        "Телеграм": "✈️", "SQL": "🗄️", "SQLite": "📘", "JavaScript": "⚡",
        "JS": "⚡", "Jinja": "🧩"
    }
    return render_template("portfolio_template.html",tool_icons=tool_icons,portfolio=portfolio,skills=skill,projects=projects)


@app.route('/')
def index():
    cursor.execute('SELECT uuid, name, avatar, bio, skills FROM portfolio')
    raw_data = cursor.fetchall()

    filter_skill=request.args.get('skill')
    if filter_skill:
        filter_skill=filter_skill.strip().lower()
    else:
        filter_skill=None

    portfolios=[]
    for uuid,name,avatar,bio,skills_str in raw_data:
        skills=[s.strip() for s in skills_str.split(',') if s.strip()]

        skills_lower=[s.lower() for s in skills]

        if filter_skill is None or filter_skill in skills_lower:
            portfolios.append({"uuid":uuid,"name":name,"avatar": avatar,"bio":bio,"skills":skills})
    tool_icons = {
        "Python": "🐍", "Flask": "🌶", "HTML": "📄", "CSS": "🎨",
        "HTML/CSS": "🖌️", "Git": "🔧", "GitHub": "🐙", "Telegram": "✈️",
        "Телеграм": "✈️", "SQL": "🗄️", "SQLite": "📘", "JavaScript": "⚡",
        "JS": "⚡", "Jinja": "🧩"
    }
    return render_template("all_portfolios.html",tool_icons=tool_icons, portfolios=portfolios,

            current_skill=filter_skill or ''
    )


@app.route('/form')
def form():
    return render_template("form.html")

@app.route('/generate',methods=['POST'])
def generate_form():
    if request.method=='POST':
        name = request.form['name']
        telegram = request.form['telegram']
        avatar = request.files.get('photo')
        uid = str(uuid.uuid4())
        avatar_filename = ''
        if avatar and avatar.filename:
            filename = secure_filename(f"{uid}_{avatar.filename}")
            avatar_path = f"static/uploads/{filename}"
            avatar.save(avatar_path)
            avatar_filename = avatar_path.replace("static/", "")
        bio = request.form.get("bio","")
        skills = request.form.get("skills","")
        github = request.form['github'].strip().replace('https://github.com/', '').replace('/', '')

        data = (uid, name, bio, github, telegram, avatar_filename, skills)
        print(data)
        cursor.execute(''' INSERT INTO portfolio (uuid,name,bio, github, telegram, avatar, skills) VALUES (?, ?, ?, ?, ?, ?, ?) ''',data)
        connection.commit()
        return redirect(url_for("index"))



if __name__ == "__main__":
    app.run()
