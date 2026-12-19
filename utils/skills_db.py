def get_learned_skills(cur, user_id):
    """Skills the user has marked as learned (cursor must be dictionary=True)."""
    cur.execute(
        "SELECT skill FROM user_skills WHERE user_id = %s ORDER BY skill",
        (user_id,),
    )
    return [row["skill"] for row in cur.fetchall()]