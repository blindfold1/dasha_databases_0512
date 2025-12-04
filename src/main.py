from fastapi import FastAPI, Request, Form, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import bcrypt
from typing import Optional, List
import traceback
import os
import sys

# Устанавливаем кодировку для Windows
if sys.platform == 'win32':
    for key in list(os.environ.keys()):
        if 'PG' in key.upper() and key != 'PGCLIENTENCODING':
            try:
                del os.environ[key]
            except:
                pass
    os.environ['PGCLIENTENCODING'] = 'UTF8'
    os.environ['LANG'] = 'en_US.UTF-8'
    os.environ['LC_ALL'] = 'en_US.UTF-8'
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        except:
            pass

USE_PSYCOPG3 = False
try:
    import psycopg
    from psycopg.rows import dict_row
    USE_PSYCOPG3 = True
except ImportError:
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
    except ImportError:
        pass

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_cursor(conn):
    if USE_PSYCOPG3:
        return conn.cursor(row_factory=dict_row)
    else:
        return conn.cursor(cursor_factory=RealDictCursor)

def get_db():
    db_name = os.environ.get('DB_NAME', 'insurance') # База данных "Страховое Агентство"
    db_user = os.environ.get('DB_USER', 'postgres')
    db_password = os.environ.get('DB_PASSWORD', '3103') # Пароль по умолчанию
    db_host = os.environ.get('DB_HOST', 'localhost')
    db_port = int(os.environ.get('DB_PORT', '5432')) # Standard port
    
    passwords = [db_password] if db_password else ['3103', 'postgres', '123456', 'root', 'admin', '']
    
    last_error = None
    for pwd in passwords:
        try:
            if USE_PSYCOPG3:
                conn = psycopg.connect(
                    dbname=db_name, user=db_user, password=pwd, host=db_host, port=db_port
                )
            else:
                dsn = f"dbname={db_name} user={db_user} host={db_host} port={db_port}"
                if pwd: dsn += f" password={pwd}"
                conn = psycopg2.connect(dsn)
                with conn.cursor() as cur:
                    cur.execute("SET client_encoding TO 'UTF8'")
                conn.commit()
            
            # Сохраняем рабочий пароль в переменную окружения
            os.environ['DB_PASSWORD'] = pwd or ''
            return conn
        except Exception as e:
            last_error = e
            continue
            
    raise Exception(f"Database connection failed: {last_error}")

async def get_current_user(request: Request) -> dict:
    user_id = request.cookies.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Не авторизован")
        conn = get_db()
        cur = get_cursor(conn)
    try:
        cur.execute("""
            SELECT p.*, r.name as role_name 
            FROM person p 
            JOIN role r ON p.role_id = r.id 
            WHERE p.id = %s
        """, (user_id,))
        user = cur.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="Пользователь не найден")
        return user
    finally:
            cur.close()
            conn.close()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
async def login(request: Request, email: str = Form(...), password: str = Form(...)):
    conn = get_db()
    cur = get_cursor(conn)
    try:
        cur.execute("SELECT * FROM person WHERE email = %s", (email,))
        user = cur.fetchone()
        
        if user:
            is_valid = False
            if user['password'].startswith('$2'):
                try:
                    if bcrypt.checkpw(password.encode(), user['password'].encode()):
                        is_valid = True
                except Exception as e:
                    print(f"Bcrypt error: {e}")
                    pass
            elif user['password'] == password:
                is_valid = True
                
            if is_valid:
                response = RedirectResponse(url="/dashboard", status_code=303)
                response.set_cookie(key="user_id", value=str(user['id']), httponly=True)
                
                try:
                    cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                               (user['id'], "LOGIN", "Вход в систему", str(request.client.host) if request.client else "unknown", "INFO"))
                    conn.commit()
                except Exception as e:
                    print(f"Log error: {e}")
                    pass
                
                cur.close()
                conn.close()
                return response
        
        return templates.TemplateResponse("login.html", {"request": request, "error": "Неверный email или пароль"})
    except Exception as e:
        print(f"Login error: {e}")
        import traceback
        traceback.print_exc()
        return templates.TemplateResponse("login.html", {"request": request, "error": f"Ошибка входа: {str(e)}"})
    finally:
        try:
            cur.close()
            conn.close()
        except:
            pass

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
async def register(
    email: str = Form(...),
    password: str = Form(...),
    first_name: str = Form(...),
    last_name: str = Form(...),
    phone: Optional[str] = Form(None),
    birth_date: Optional[str] = Form(None),
    passport_number: Optional[str] = Form(None),
    role_id: int = Form(3), # 3 = client default
):
    conn = get_db()
    cur = conn.cursor() # Raw cursor for transactions
    try:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode('utf-8')
        
        phone = phone if phone else None
        birth_date = birth_date if birth_date else None
        passport_number = passport_number if passport_number else None

        query = """
            INSERT INTO person (role_id, first_name, last_name, email, password, phone, birth_date, passport_number) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) 
            RETURNING id
        """
        params = (role_id, first_name, last_name, email, hashed, phone, birth_date, passport_number)
        
        if USE_PSYCOPG3:
            cur.execute(query, params)
            person_id = cur.fetchone()[0]
        else:
            cur.execute(query, params)
            person_id = cur.fetchone()[0]
            
        # Create Role Details
        if role_id == 3: # Client
            cur.execute("INSERT INTO client_details (person_id, registration_date) VALUES (%s, CURRENT_DATE)", (person_id,))
        elif role_id == 2: # Agent
            cur.execute("INSERT INTO agent_details (person_id, hire_date, commission_rate) VALUES (%s, CURRENT_DATE, 5.0)", (person_id,))
        elif role_id == 1: # Admin
            cur.execute("INSERT INTO admin_details (person_id, position, permissions) VALUES (%s, %s, %s)", (person_id, "Администратор", "ALL"))
            
        conn.commit()
        
        # Log registration
        try:
            cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                       (person_id, "REGISTER", "Регистрация нового пользователя", "127.0.0.1", "INFO"))
            conn.commit()
        except:
            pass
        
        response = RedirectResponse("/dashboard", status_code=303)
        response.set_cookie(key="user_id", value=str(person_id))
        return response
        
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    
    role_id = current_user['role_id']
    stats = {}
    
    if role_id == 1: # Admin
        cur.execute("SELECT COUNT(*) as c FROM person")
        stats['users_count'] = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) as c FROM policy WHERE status='active'")
        stats['active_policies'] = cur.fetchone()['c']
        cur.execute("SELECT SUM(amount) as s FROM payment")
        result = cur.fetchone()
        stats['total_revenue'] = result['s'] if result['s'] else 0
        cur.close()
        conn.close()
        return templates.TemplateResponse("admin_dashboard.html", {"request": request, "user": current_user, "stats": stats})
        
    elif role_id == 2: # Agent
        cur.execute("SELECT COUNT(*) as c FROM policy WHERE agent_id = %s", (current_user['id'],))
        stats['my_sales'] = cur.fetchone()['c']
        cur.close()
        conn.close()
        return templates.TemplateResponse("employee_dashboard.html", {"request": request, "user": current_user, "stats": stats})
        
    else: # Client
        cur.execute("SELECT COUNT(*) as c FROM policy WHERE client_id = %s", (current_user['id'],))
        stats['my_policies'] = cur.fetchone()['c']
        cur.close()
        conn.close()
        return templates.TemplateResponse("client_dashboard.html", {"request": request, "user": current_user, "stats": stats})

# ============= USER MANAGEMENT (Admin only) =============
@app.get("/users", response_class=HTMLResponse)
async def list_users(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = get_cursor(conn)
    
    cur.execute("""
        SELECT p.id, p.email, p.first_name, p.last_name, r.name as role_name, p.role_id
        FROM person p 
        JOIN role r ON p.role_id = r.id
        ORDER BY p.id
    """)
    users = cur.fetchall()
    
    # Add policy count for each user
    for user in users:
        cur.execute("SELECT COUNT(*) as c FROM policy WHERE client_id = %s", (user['id'],))
        result = cur.fetchone()
        user['policy_count'] = result['c'] if result else 0
    
    cur.close()
    conn.close()
    return templates.TemplateResponse("users.html", {
        "request": request, 
        "users": users, 
        "user": current_user
    })

@app.get("/users/create", response_class=HTMLResponse)
async def user_create_form(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return templates.TemplateResponse("user_form.html", {"request": request, "user": current_user, "action": "Создать"})

@app.post("/users/create")
async def user_create(
    email: str = Form(...),
    password: str = Form(...),
    first_name: str = Form(None),
    last_name: str = Form(None),
    role_id: int = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode('utf-8')
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO person (email, password, first_name, last_name, role_id) VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (email, hashed, first_name, last_name, role_id)
        )
        person_id = cur.fetchone()[0]
        
        # Create role details
        if role_id == 3:
            cur.execute("INSERT INTO client_details (person_id, registration_date) VALUES (%s, CURRENT_DATE)", (person_id,))
        elif role_id == 2:
            cur.execute("INSERT INTO agent_details (person_id, hire_date, commission_rate) VALUES (%s, CURRENT_DATE, 5.0)", (person_id,))
        elif role_id == 1:
            cur.execute("INSERT INTO admin_details (person_id, position, permissions) VALUES (%s, %s, %s)", (person_id, "Администратор", "ALL"))
        
        conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "USER_CREATED", f"Создан пользователь {email}", "127.0.0.1", "INFO"))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()
    return RedirectResponse("/users", status_code=303)

@app.get("/users/edit/{user_id}", response_class=HTMLResponse)
async def user_edit_form(request: Request, user_id: int, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = get_cursor(conn)
    cur.execute("SELECT * FROM person WHERE id = %s", (user_id,))
    edit_user = cur.fetchone()
    cur.close()
    conn.close()
    if not edit_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return templates.TemplateResponse("user_form.html", {"request": request, "user": current_user, "edit_user": edit_user, "action": "Редактировать"})

@app.post("/users/update/{user_id}")
async def user_update(
    user_id: int,
    email: str = Form(...),
    first_name: str = Form(None),
    last_name: str = Form(None),
    role_id: int = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE person SET email = %s, first_name = %s, last_name = %s, role_id = %s WHERE id = %s",
            (email, first_name, last_name, role_id, user_id)
        )
        conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "USER_UPDATED", f"Обновлен пользователь ID {user_id}", "127.0.0.1", "INFO"))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()
    return RedirectResponse("/users", status_code=303)

@app.post("/users/delete/{user_id}")
async def user_delete(user_id: int, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM person WHERE id = %s", (user_id,))
    conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "USER_DELETED", f"Удален пользователь ID {user_id}", "127.0.0.1", "WARNING"))
    conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
    cur.close()
    conn.close()
    return RedirectResponse("/users", status_code=303)

# ============= PRODUCTS =============
@app.get("/products", response_class=HTMLResponse)
async def list_products(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    cur.execute("SELECT * FROM insurance_product WHERE is_active = 1 ORDER BY name")
    products = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("studios.html", {"request": request, "studios": products, "user": current_user, "is_product": True})

@app.get("/products/create", response_class=HTMLResponse)
async def product_create_form(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    return templates.TemplateResponse("studio_form.html", {"request": request, "user": current_user, "action": "Добавить", "is_product": True})

@app.post("/products/create")
async def product_create(
    name: str = Form(...),
    description: str = Form(None),
    base_price: float = Form(...),
    coverage_description: str = Form(None),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO insurance_product (name, description, base_price, coverage_description) VALUES (%s, %s, %s, %s)", 
                   (name, description, base_price, coverage_description))
    conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "PRODUCT_CREATED", f"Создан продукт {name}", "127.0.0.1", "INFO"))
    conn.commit()
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
    cur.close()
    conn.close()
    return RedirectResponse("/products", status_code=303)

# ============= POLICIES =============
@app.get("/policies", response_class=HTMLResponse)
async def list_policies(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    
    if current_user['role_id'] == 3: # Client
        cur.execute("""
            SELECT p.*, prod.name as product_name, a.last_name as agent_name 
            FROM policy p
            JOIN insurance_product prod ON p.product_id = prod.id
            JOIN person a ON p.agent_id = a.id
            WHERE p.client_id = %s
            ORDER BY p.start_date DESC
        """, (current_user['id'],))
    elif current_user['role_id'] == 2: # Agent
        cur.execute("""
            SELECT p.*, prod.name as product_name, c.last_name as client_name
            FROM policy p
            JOIN insurance_product prod ON p.product_id = prod.id
            JOIN person c ON p.client_id = c.id
            WHERE p.agent_id = %s
            ORDER BY p.start_date DESC
        """, (current_user['id'],))
    else: # Admin
        cur.execute("""
            SELECT p.*, prod.name as product_name, c.last_name as client_name, a.last_name as agent_name
            FROM policy p
            JOIN insurance_product prod ON p.product_id = prod.id
            JOIN person c ON p.client_id = c.id
            JOIN person a ON p.agent_id = a.id
            ORDER BY p.start_date DESC
        """)
        
    policies = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("bookings.html", {"request": request, "bookings": policies, "user": current_user, "is_policy": True})

@app.get("/policies/create", response_class=HTMLResponse)
async def policy_create_form(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Только для администраторов и агентов")
    conn = get_db()
    cur = get_cursor(conn)
    cur.execute("SELECT * FROM insurance_product WHERE is_active = 1")
    products = cur.fetchall()
    cur.execute("SELECT p.id, p.first_name, p.last_name FROM person p JOIN client_details c ON p.id = c.person_id")
    clients = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("booking_form.html", {
        "request": request,
        "user": current_user,
        "products": products,
        "clients": clients,
        "is_policy": True
    })

@app.post("/policies/create")
async def policy_create(
    request: Request,
    client_id: int = Form(...),
    product_id: int = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(None),
    premium_amount: float = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        # Generate policy number
        cur.execute("SELECT COUNT(*) as c FROM policy")
        count = cur.fetchone()[0]
        policy_number = f"POL-{count + 1:04d}"
        
        cur.execute("""
            INSERT INTO policy (policy_number, client_id, agent_id, product_id, start_date, end_date, premium_amount, status) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'active')
            RETURNING id
        """, (policy_number, client_id, current_user['id'], product_id, start_date, end_date, premium_amount))
        policy_id = cur.fetchone()[0]
        
    conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "POLICY_CREATED", f"Создан полис {policy_number}", request.client.host, "INFO"))
    conn.commit()
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
    cur.close()
    conn.close()
    return RedirectResponse("/policies", status_code=303)

@app.get("/policies/edit/{policy_id}", response_class=HTMLResponse)
async def policy_edit_form(request: Request, policy_id: int, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = get_cursor(conn)
    try:
        cur.execute("SELECT * FROM policy WHERE id = %s", (policy_id,))
        policy = cur.fetchone()
        if not policy:
            raise HTTPException(status_code=404, detail="Полис не найден")
        
        # Проверка прав для агента (может редактировать только свои полисы)
        if current_user['role_id'] == 2 and policy['agent_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Вы можете редактировать только свои полисы")
        
        cur.execute("SELECT * FROM insurance_product WHERE is_active = 1")
        products = cur.fetchall()
        cur.execute("SELECT p.id, p.first_name, p.last_name FROM person p JOIN client_details c ON p.id = c.person_id")
        clients = cur.fetchall()
    finally:
    cur.close()
    conn.close()
    return templates.TemplateResponse("booking_form.html", {
        "request": request,
        "user": current_user,
        "products": products,
        "clients": clients,
        "policy": policy,
        "is_policy": True,
        "action": "Редактировать"
    })

@app.post("/policies/update/{policy_id}")
async def policy_update(
    request: Request,
    policy_id: int,
    client_id: int = Form(...),
    product_id: int = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(None),
    premium_amount: float = Form(...),
    status: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        # Проверка прав для агента
        if current_user['role_id'] == 2:
            cur.execute("SELECT agent_id FROM policy WHERE id = %s", (policy_id,))
            policy = cur.fetchone()
            if not policy or policy[0] != current_user['id']:
                raise HTTPException(status_code=403, detail="Вы можете редактировать только свои полисы")
        
        cur.execute("""
            UPDATE policy 
            SET client_id = %s, product_id = %s, start_date = %s, end_date = %s, 
                premium_amount = %s, status = %s
            WHERE id = %s
        """, (client_id, product_id, start_date, end_date, premium_amount, status, policy_id))
        
    conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "POLICY_UPDATED", f"Обновлен полис ID {policy_id}", request.client.host, "INFO"))
    conn.commit()
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
    cur.close()
    conn.close()
    return RedirectResponse("/policies", status_code=303)

# ============= CLAIMS =============
@app.get("/claims", response_class=HTMLResponse)
async def list_claims(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    
    if current_user['role_id'] == 3:
        cur.execute("""
            SELECT c.*, p.policy_number 
            FROM claim c
            JOIN policy p ON c.policy_id = p.id
            WHERE p.client_id = %s
            ORDER BY c.claim_date DESC
        """, (current_user['id'],))
    elif current_user['role_id'] == 2: # Agent - видит заявки по своим полисам
        cur.execute("""
            SELECT c.*, p.policy_number, pers.last_name as client_name, pers.first_name as client_first_name
            FROM claim c
            JOIN policy p ON c.policy_id = p.id
            JOIN person pers ON p.client_id = pers.id
            WHERE p.agent_id = %s
            ORDER BY c.claim_date DESC
        """, (current_user['id'],))
    else: # Admin - видит все заявки
        cur.execute("""
            SELECT c.*, p.policy_number, pers.last_name as client_name, pers.first_name as client_first_name
            FROM claim c
            JOIN policy p ON c.policy_id = p.id
            JOIN person pers ON p.client_id = pers.id
            ORDER BY c.claim_date DESC
        """)
        
    claims = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("tracks.html", {"request": request, "tracks": claims, "user": current_user, "is_claim": True})

@app.get("/claims/create", response_class=HTMLResponse)
async def claim_create_form(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    if current_user['role_id'] == 3:
        cur.execute("""
            SELECT p.id, p.policy_number 
            FROM policy p
            WHERE p.client_id = %s AND p.status = 'active'
        """, (current_user['id'],))
    else:
        cur.execute("SELECT id, policy_number FROM policy WHERE status = 'active'")
    policies = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("track_form.html", {
        "request": request,
        "user": current_user,
        "policies": policies,
        "is_claim": True
    })

@app.post("/claims/create")
async def claim_create(
    request: Request,
    policy_id: int = Form(...),
    incident_date: str = Form(...),
    description: str = Form(...),
    claimed_amount: float = Form(...),
    current_user: dict = Depends(get_current_user)
):
    conn = get_db()
    cur = conn.cursor()
    try:
        # Check policy ownership if client
        if current_user['role_id'] == 3:
            cur.execute("SELECT client_id FROM policy WHERE id = %s", (policy_id,))
            policy = cur.fetchone()
            if not policy or policy[0] != current_user['id']:
                raise HTTPException(status_code=403, detail="Полис не принадлежит вам")
        
        cur.execute("""
            INSERT INTO claim (policy_id, incident_date, description, claimed_amount, status) 
            VALUES (%s, %s, %s, %s, 'new')
        """, (policy_id, incident_date, description, claimed_amount))
        
                conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "CLAIM_CREATED", f"Создан страховой случай для полиса {policy_id}", request.client.host, "WARNING"))
        conn.commit()
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()
    return RedirectResponse("/claims", status_code=303)

@app.get("/claims/edit/{claim_id}", response_class=HTMLResponse)
async def claim_edit_form(request: Request, claim_id: int, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = get_cursor(conn)
    try:
    cur.execute("""
            SELECT c.*, p.policy_number, p.agent_id
            FROM claim c
            JOIN policy p ON c.policy_id = p.id
            WHERE c.id = %s
        """, (claim_id,))
        claim = cur.fetchone()
        if not claim:
            raise HTTPException(status_code=404, detail="Страховой случай не найден")
        
        # Проверка прав для агента (может редактировать только случаи по своим полисам)
        if current_user['role_id'] == 2 and claim['agent_id'] != current_user['id']:
            raise HTTPException(status_code=403, detail="Вы можете редактировать только случаи по своим полисам")
        
        cur.execute("SELECT id, policy_number FROM policy WHERE status = 'active'")
        policies = cur.fetchall()
    finally:
    cur.close()
    conn.close()
    return templates.TemplateResponse("track_form.html", {
        "request": request,
        "user": current_user,
        "policies": policies,
        "claim": claim,
        "is_claim": True,
        "action": "Редактировать"
    })

@app.post("/claims/update/{claim_id}")
async def claim_update(
    request: Request,
    claim_id: int,
    policy_id: int = Form(...),
    incident_date: str = Form(...),
    description: str = Form(...),
    claimed_amount: float = Form(...),
    approved_amount: float = Form(None),
    status: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user['role_id'] not in [1, 2]:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = conn.cursor()
    try:
        # Проверка прав для агента
        if current_user['role_id'] == 2:
            cur.execute("SELECT agent_id FROM policy WHERE id = %s", (policy_id,))
            policy = cur.fetchone()
            if not policy or policy[0] != current_user['id']:
                raise HTTPException(status_code=403, detail="Вы можете редактировать только случаи по своим полисам")
        
        cur.execute("""
            UPDATE claim 
            SET policy_id = %s, incident_date = %s, description = %s, 
                claimed_amount = %s, approved_amount = %s, status = %s
            WHERE id = %s
        """, (policy_id, incident_date, description, claimed_amount, approved_amount, status, claim_id))
        
        conn.commit()
        
        # Log action
        cur.execute("INSERT INTO user_log (person_id, action_type, action_description, ip_address, severity) VALUES (%s, %s, %s, %s, %s)", 
                   (current_user['id'], "CLAIM_UPDATED", f"Обновлен страховой случай ID {claim_id}", request.client.host, "INFO"))
        conn.commit()
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cur.close()
        conn.close()
    return RedirectResponse("/claims", status_code=303)

# ============= PAYMENTS =============
@app.get("/payments", response_class=HTMLResponse)
async def list_payments(request: Request, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cur = get_cursor(conn)
    
    if current_user['role_id'] == 3:
    cur.execute("""
            SELECT pay.*, p.policy_number 
            FROM payment pay
            JOIN policy p ON pay.policy_id = p.id
            WHERE p.client_id = %s
            ORDER BY pay.payment_date DESC
        """, (current_user['id'],))
    else:
    cur.execute("""
            SELECT pay.*, p.policy_number, pers.last_name as client_name
            FROM payment pay
            JOIN policy p ON pay.policy_id = p.id
            JOIN person pers ON p.client_id = pers.id
            ORDER BY pay.payment_date DESC
        """)
        
    payments = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("payments.html", {"request": request, "payments": payments, "user": current_user})

# ============= LOGS =============
@app.get("/logs", response_class=HTMLResponse)
async def list_logs(request: Request, current_user: dict = Depends(get_current_user)):
    if current_user['role_id'] != 1:
        raise HTTPException(status_code=403, detail="Доступ запрещён")
    conn = get_db()
    cur = get_cursor(conn)
    cur.execute("""
        SELECT l.*, p.email, p.last_name 
        FROM user_log l 
        LEFT JOIN person p ON l.person_id = p.id 
        ORDER BY l.action_time DESC LIMIT 100
    """)
    logs = cur.fetchall()
    cur.close()
    conn.close()
    return templates.TemplateResponse("logs.html", {"request": request, "logs": logs, "user": current_user})

@app.get("/logout")
async def logout():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie("user_id")
    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
