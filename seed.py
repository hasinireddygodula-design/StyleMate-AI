from app import app, q, hp
with app.app_context():
    q("INSERT OR IGNORE INTO users(name,email,pw,dob,gender,body) VALUES(?,?,?,?,?,?)","Demo User","demo@stylemate.test",hp("Demo@1234"),"2000-05-15","Female","Pear")
print("Demo login: demo@stylemate.test / Demo@1234")
