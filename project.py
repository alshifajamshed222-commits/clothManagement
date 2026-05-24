import streamlit as st
import mysql.connector
import pandas as pd
import datetime
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split


# PAGE CONFIG

st.set_page_config(
    page_title="AI Cloth Donation System",
    layout="wide"
)


# MYSQL CONNECTION

def get_connection():

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234@",     # your mysql password
        database="cloth_donation"
    )


# LOGIN FUNCTION

def login(username, password):

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT * FROM users
        WHERE username=%s AND password=%s
        """,
        (username, password)
    )

    user = cursor.fetchone()

    conn.close()

    return user


# SIGNUP FUNCTION

def signup(username, password, role):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users
        (username, password, role)

        VALUES (%s, %s, %s)
        """,
        (username, password, role)
    )

    conn.commit()

    conn.close()


# NGO SIGNUP

def signup_ngo(username, ngo_name, location, category):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO ngos
        (
            ngo_name,
            category,
            location,
            emergency_level,
            received,
            username
        )

        VALUES (%s,%s,%s,%s,%s,%s)
        """,
        (
            ngo_name,
            category,
            location,
            50,
            0,
            username
        )
    )

    conn.commit()

    conn.close()


# GET NGO DATA

def get_ngos():

    conn = get_connection()

    df = pd.read_sql(
        "SELECT * FROM ngos",
        conn
    )

    conn.close()

    return df


# GET DONATION DATA

def get_donations():

    conn = get_connection()

    df = pd.read_sql(
        "SELECT * FROM donations",
        conn
    )

    conn.close()

    return df


# GET FEEDBACK DATA

def get_feedback():

    conn = get_connection()

    df = pd.read_sql(
        "SELECT * FROM feedback",
        conn
    )

    conn.close()

    return df

#MODEL

def train_prediction_model():

    ngos=get_ngos()
    # if not enough data
    if len(ngos) < 2:
        return None,None,None
    
    #features
    X=ngos[
        [
            " emergency_level",
            " recieved "
        ]
    ]
    y=ngos["recieved"]

    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2,random_state=42 )

    model=RandomForestRegressor(n_estimators=100,random_state=42)

    model.fit(X_train,y_train )

    # Testing Accuracy
    score = model.score( X_test,y_test)

    # Prediction
    ngos["predicted_need"] = model.predict(X)

    return ngos, model, score

# AI NGO ASSIGNMENT

def assign_ngo():

    conn = get_connection()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT * FROM ngos
        ORDER BY emergency_level DESC,
        received ASC
        LIMIT 1
        """
    )

    ngo = cursor.fetchone()

    conn.close()

    # if no NGO exists
    if ngo is None:
        return None

    return ngo["ngo_name"]


# ADD DONATION

def add_donation(
    donor,
    clothes,
    qty,
    location,
    ngo
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO donations
        (
            donor_name,
            clothes_type,
            quantity,
            location,
            ngo_assigned,
            status,
            date
        )

        VALUES
        (%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            donor,
            clothes,
            qty,
            location,
            ngo,
            "Pending",
            datetime.datetime.now()
        )
    )

    # update NGO donation count
    cursor.execute(
        """
        UPDATE ngos
        SET received = received + %s
        WHERE ngo_name = %s
        """,
        (
            qty,
            ngo
        )
    )

    conn.commit()

    conn.close()


# ADD FEEDBACK

def add_feedback(
    ngo,
    donor,
    rating,
    comment
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO feedback
        (
            ngo_name,
            donor_name,
            rating,
            comment
        )

        VALUES (%s,%s,%s,%s)
        """,
        (
            ngo,
            donor,
            rating,
            comment
        )
    )

    conn.commit()

    conn.close()


# LOGIN PAGE

def login_page():

    st.sidebar.title("Account")

    option = st.sidebar.radio(
        "Select Option",
        [
            "Login",
            "Signup as Donor",
            "Signup as NGO"
        ]
    )

    
    # LOGIN
    
    if option == "Login":

        st.title(
            "🔐 AI Cloth Donation System Login"
        )

        username = st.text_input(
            "Username"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            user = login(
                username,
                password
            )

            if user:

                st.session_state.logged_in = True

                st.session_state.role = user["role"]

                st.session_state.username = username

                st.success(
                    "Login Successful"
                )

                st.rerun()

            else:

                st.error(
                    "Invalid Username or Password"
                )

  
    # DONOR SIGNUP
    
    elif option == "Signup as Donor":

        st.title("👤 Donor Signup")

        username = st.text_input(
            "Create Username"
        )

        password = st.text_input(
            "Create Password",
            type="password"
        )

        if st.button(
            "Create Donor Account"
        ):

            signup(
                username,
                password,
                "donor"
            )

            st.success(
                "Donor Account Created Successfully!"
            )

   
    # NGO SIGNUP
    
    elif option == "Signup as NGO":

        st.title("🏢 NGO Signup")

        username = st.text_input(
            "Create Username"
        )

        password = st.text_input(
            "Create Password",
            type="password"
        )

        ngo_name = st.text_input(
            "NGO Name"
        )

        ngo_location = st.text_input(
            "NGO Location"
        )

        ngo_category = st.text_input(
            "NGO Category"
        )

        if st.button(
            "Create NGO Account"
        ):

            signup(
                username,
                password,
                "ngo"
            )

            signup_ngo(
                username,
                ngo_name,
                ngo_location,
                ngo_category
            )

            st.success(
                "NGO Account Created Successfully!"
            )


# SESSION STATE

if "logged_in" not in st.session_state:

    st.session_state.logged_in = False

if "role" not in st.session_state:

    st.session_state.role = None

if "username" not in st.session_state:

    st.session_state.username = None


# STOP IF NOT LOGGED IN

if not st.session_state.logged_in:

    login_page()

    st.stop()


# LOGOUT

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False

    st.session_state.role = None

    st.session_state.username = None

    st.rerun()


# SIDEBAR MENU

st.sidebar.title("Menu")

if st.session_state.role == "donor":

    menu = st.sidebar.selectbox(
        "Select",
        [
            "Donate Clothes",
            "Feedback",
            "Analytics"
        ]
    )

elif st.session_state.role == "ngo":

    menu = st.sidebar.selectbox(
        "Select",
        [
            "NGO Dashboard",
            "Analytics"
        ]
    )

else:

    menu = st.sidebar.selectbox(
        "Select",
        [
            "Analytics"
        ]
    )


# MAIN TITLE

st.title(
    "🧥 AI Cloth Donation System"
)


# DONATION PAGE

if menu == "Donate Clothes":

    st.header("Donate Clothes")

    donor = st.text_input(
        "Donor Name"
    )

    clothes = st.text_input(
        "Clothes Type"
    )

    qty = st.number_input(
        "Quantity",
        min_value=1
    )

    location = st.text_input(
        "Location"
    )

    if st.button("Donate"):

        ngo = assign_ngo()

        # no NGO exists
        if ngo is None:

            st.error(
                "No NGO Registered Yet!"
            )

        else:

            add_donation(
                donor,
                clothes,
                qty,
                location,
                ngo
            )

            st.success(
                f"Donation Assigned to NGO: {ngo}"
            )

    st.subheader(
        "Recent Donations"
    )

    st.dataframe(
        get_donations()
    )


# NGO DASHBOARD

elif menu == "NGO Dashboard":

    st.header(
        "NGO Dashboard"
    )

    st.subheader(
        "NGO Data"
    )

    st.dataframe(
        get_ngos()
    )

    st.subheader(
        "All Donations"
    )

    st.dataframe(
        get_donations()
    )


# FEEDBACK PAGE

elif menu == "Feedback":

    st.header("Feedback")

    ngo = st.text_input(
        "NGO Name"
    )

    donor = st.text_input(
        "Donor Name"
    )

    rating = st.slider(
        "Rating",
        1,
        5
    )

    comment = st.text_area(
        "Comment"
    )

    if st.button(
        "Submit Feedback"
    ):

        add_feedback(
            ngo,
            donor,
            rating,
            comment
        )

        st.success(
            "Feedback Submitted Successfully!"
        )

    st.subheader(
        "All Feedback"
    )

    st.dataframe(
        get_feedback()
    )

# ANALYTICS PAGE

elif menu == "Analytics":

    st.header(
        "Analytics Dashboard"
    )

    ngos = get_ngos()

    donations = get_donations()

    # GRAPH 1
    
    st.subheader(
        "NGO Emergency Levels"
    )

    fig1 = px.bar(
        ngos,
        x="ngo_name",
        y="emergency_level",
        title="Emergency Level of NGOs"
    )

    st.plotly_chart(fig1)

  
    # GRAPH 2
   
    st.subheader(
        "Donations Received"
    )

    fig2 = px.bar(
        ngos,
        x="ngo_name",
        y="received",
        title="NGO Donation Count"
    )

    st.plotly_chart(fig2)

    
    # GRAPH 3
  
    st.subheader(
        "Donation Timeline"
    )

    if len(donations) > 0:

        donations["date"] = pd.to_datetime(
            donations["date"]
        )

        fig3 = px.histogram(
            donations,
            x="date",
            title="Donation Timeline"
        )

        st.plotly_chart(fig3)

    
    # GRAPH 4
    
    st.subheader(
        "Donation Distribution"
    )

    fig4 = px.pie(
        ngos,
        names="ngo_name",
        values="received",
        title="NGO Donation Share"
    )

    st.plotly_chart(fig4)

       
    # AI PREDICTION SECTION
   
    st.subheader( "AI Emergency Prediction")

    prediction_data, model, score = train_prediction_model()

    if prediction_data is not None:

        st.write(f"Model Accuracy: {score:.2f}")

        st.dataframe(
            prediction_data[
                [
                    "ngo_name",
                    "emergency_level",
                    "received",
                    "predicted_need"
                ]
            ]
        )

        # Prediction Graph
        fig5 = px.bar(
            prediction_data,
            x="ngo_name",
            y="predicted_need",
            title="Predicted NGO Donation Need"
        )

        st.plotly_chart(fig5)

    else:

        st.warning(
            "Not enough NGO data for AI prediction."
        )