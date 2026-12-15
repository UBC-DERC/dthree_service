INSERT INTO dairy.cattlebreeds (breedname, externalid, synonyms, externaldatabaseid)
VALUES (%s, %s, %s)
ON CONFLICT (breedname, externalid) DO NOTHING;
