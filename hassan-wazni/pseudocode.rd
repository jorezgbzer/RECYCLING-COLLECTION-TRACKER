BEGIN

    INPUT collection_id

    IF collection_id is empty OR already exists THEN
        OUTPUT "Invalid or existing ID"
    ELSE
        INPUT group
        INPUT material

        IF group is empty OR material is empty THEN
            OUTPUT "Invalid information"
        ELSE
            INPUT weight

            WHILE weight <= 0 DO
                OUTPUT "Weight must be positive"
                INPUT weight

            INPUT week

            WHILE week < 1 OR week > 52 DO
                OUTPUT "Invalid week"
                INPUT week

            CREATE new collection record
            ADD record to collections

            OUTPUT "Collection added"

END
