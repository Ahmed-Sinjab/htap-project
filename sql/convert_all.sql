DO $$
DECLARE c regclass;
BEGIN
  FOR c IN SELECT show_chunks('exp.wide') LOOP
    CALL convert_to_columnstore(c);
  END LOOP;
END $$;
