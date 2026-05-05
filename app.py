from Flask import Flask, render_template, request, redirect, session
from db import Base, engine , Sessionlocal
import models
import pyPDF2 
import docx 
import json

app = Flask(__name__)
app.secret_key ="secret123"

Base.metadata.create_all(bind=engine)

#HOME
@app.route("/")
def home():
    if"user" in session:
        return redirect("/dashboard")
    return redirect("/login")

#----SIGNUP
@app.route("/signup",methods=["GET","POST"])
def signup():
    db = Sessionlocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        existing_user = db.query(models.users).filter_by(email=email).first()
        if existing_user:
            return "User already exists"
        
        user = models.user(email, password=password)
        db.add(user)
        db.commit()

        return redirect("/login")
    return render_template("signup.html")

#LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    db = Sessionlocal()

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = db.query(models.User).filter_by(email=email, password=password).first()

        if user:
            session["user"] = user.email
            return redirect("/dashboard")
        else:
            return "invalid credentials"
        
    return render_template("login.html")

#DASHBOARD
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    
    result = None

    if request.method =="POST":
        user_goal = request.form.get("role")
        resume_text = request.form.get("resume")

        file = request.files.get("file")

        #file handling
        if file and file.name != "":
            if file.filename.endswith(".pdf"):
                try:
                    pdf_reader = pyPDF2.pdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""
                    resume_text = text
                except Exception as e:
                    result ={"error": f"PDF error: {s}"}
            elif file.filename.endswith(".docx"):
                try:
                    doc = docx.Document(file)
                    text=""
                    for para in docs.paragraph:
                        text += para.text +"\n"
                    resume_text = text
                except Exception as e:
                    result = {"error:" f"Docx error: {str(e)}"}

                    #save to db
                    db = Sessionlocal()
                    user = db.query(models.User).filter_by(email=session["user"]).first()

                    report = models.Report (
                        user_id = user.id,
                        resume_text = resume_text,
                        results = json.dumps(result)

                    )
                    
                    db.add(report)
                    db.commit()
                
                except Exception as e:
                    result = {"error": f"AI error: {str(e)}"}
            return render_template(
                "dashboard.html",
                user=session["user"],
                result = result
            )
        
#history
@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/login")
    
    db = Sessionlocal()
    user = db.query(models.User).filter_by(email=session["user"]).first()

    report = db.query(models.Report).filter_by(user_id = user.id).all()

    #convert JSON string > dict
    parsred_reports= []
    for r in report:
        try:
            parsred_result = json.loads(r.result)
        except:
            parsred_result = []

        parsred_reports.append({
            "resume":r.resume_text,
            "result":parsred_result
        })

    return render_template("history.html", reports=parsred_reports)

#logout route
@app.route("/logout")
def logout():
    session.pop("user",None)
    return redirect ("/login")


if __name__=="__main__":
    app.run(debug=True)


