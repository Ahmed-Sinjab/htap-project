DO $$
DECLARE c regclass;
BEGIN
  FOR c IN SELECT show_chunks('exp.wide') LOOP
    PERFORM compress_chunk(c, recompress => true);
  END LOOP;
END $$;
