-generate requirements.txt --> it's like package.json
pip freeze > requirements.txt
 
-use it in another machine --> like npm i
install venv
pip install -r requirements.txt


step0: run this everytime
windows:
    source env\Scripts\activate
ubuntu:
    source env/bin/activate

step1 : install and create v-env
windows:
    pip install virtualenv
    virtualenv env
    source env\Scripts\activate
ubuntu:
    sudo apt install python3-venv python3-full -y
    python3 -m venv env
    source env/bin/activate
pip install django django-rest-framework django-cors-headers djoser pillow stripe dotenv

step2: create a new project
django-admin startproject eshop

step3: run project
python manage.py runserver

step4: migration
python manage.py makemigrations
python manage.py migrate

step5: user managment
python manage.py createsuperuser