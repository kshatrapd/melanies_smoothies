# Import Python packages
import streamlit as st
from snowflake.snowpark.functions import col
import requests


# Write directly to the app
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your custom smoothie!")


name_on_order = st.text_input("Name on Smoothie")

st.write(
    "The name on your smoothie will be:",
    name_on_order
)


# Connect to Snowflake
cnx = st.connection("snowflake")
session = cnx.session()


# Read both required columns
my_dataframe = (
    session
    .table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
    .select(
        col("FRUIT_NAME"),
        col("SEARCH_ON")
    )
)


# Convert the Snowpark DataFrame to Pandas
pd_df = my_dataframe.to_pandas()


# Pass a list of fruit names to the Streamlit multiselect
ingredients_list = st.multiselect(
    "Choose up to 5 ingredients:",
    pd_df["FRUIT_NAME"].tolist(),
    max_selections=5
)


if ingredients_list:

    ingredients_string = ""

    for fruit_chosen in ingredients_list:

        ingredients_string += fruit_chosen + " "

        search_on = pd_df.loc[
            pd_df["FRUIT_NAME"] == fruit_chosen,
            "SEARCH_ON"
        ].iloc[0]

        st.write(
            "The search value for",
            fruit_chosen,
            "is",
            search_on
        )

        st.subheader(
            fruit_chosen + " Nutrition Information"
        )

        smoothiefroot_response = requests.get(
            f"https://my.smoothiefroot.com/api/fruit/{search_on}",
            timeout=10
        )

        if smoothiefroot_response.status_code == 200:
            st.dataframe(
                smoothiefroot_response.json(),
                use_container_width=True
            )
        else:
            st.error(
                f"Could not retrieve nutrition information "
                f"for {fruit_chosen}."
            )


    # Place the button outside the for loop
    time_to_insert = st.button("Submit Order")


    if time_to_insert:

        if not name_on_order.strip():
            st.warning("Please enter a name for the smoothie.")

        else:
            my_insert_stmt = """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                    (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
            """

            session.sql(
                my_insert_stmt,
                params=[
                    ingredients_string.strip(),
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                f"Your smoothie is ordered, {name_on_order}!",
                icon="✅"
            )
