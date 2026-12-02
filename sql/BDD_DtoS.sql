CREATE TABLE "pays" (
  "id_pays" char(2) UNIQUE NOT NULL,
  "nom_pays" varchar(255) NOT NULL,
  PRIMARY KEY ("id_pays")
);

CREATE TABLE "circuits" (
  "id_circuit" int UNIQUE NOT NULL,
  "ref_circuit" varchar(255) UNIQUE NOT NULL,
  "nom_circuit" varchar(255) NOT NULL,
  "id_pays" varchar(2) NOT NULL,
  PRIMARY KEY ("id_circuit")
);

CREATE TABLE "pilotes" (
  "id_pilote" int UNIQUE NOT NULL,
  "nom_pilote" varchar(255) NOT NULL,
  "prenom_pilote" varchar(255) NOT NULL,
  "id_pays" int NOT NULL,
  PRIMARY KEY ("id_pilote")
);

CREATE TABLE "ecuries" (
  "id_ecurie" int UNIQUE NOT NULL,
  "ref_ecurie" varchar(255) UNIQUE NOT NULL,
  "nom_ecurie" varchar(255) NOT NULL,
  "code_couleur" varchar(10) NOT NULL,
  "id_pays" int NOT NULL,
  PRIMARY KEY ("id_ecurie")
);

CREATE TABLE "saisons" (
  "id_saison" int UNIQUE NOT NULL,
  "id_reglementation" int NOT NULL,
  PRIMARY KEY ("id_saison")
);

CREATE TABLE "reglementations" (
  "id_reglementation" int UNIQUE NOT NULL,
  "nom_ere" varchar(255) NOT NULL,
  "caracteristiques" varchar(255) NOT NULL,
  "annee_deb_regle" int NOT NULL,
  "annee_fin_regle" int,
  PRIMARY KEY ("id_reglementation")
);

CREATE TABLE "grand_prix" (
  "id_grand_prix" int UNIQUE NOT NULL,
  "id_saison" int NOT NULL,
  "id_circuit" int NOT NULL,
  "nom_grand_prix" varchar(255) NOT NULL,
  "date_grand_prix" date NOT NULL,
  PRIMARY KEY ("id_grand_prix")
);

CREATE TABLE "resultats_laps" (
  "id_grand_prix" int NOT NULL,
  "id_pilote" int NOT NULL,
  "id_lap" int NOT NULL,
  "id_ecurie" int NOT NULL,
  "id_statu" int NOT NULL,
  "lap_time" time,
  "lap_length" float,
  PRIMARY KEY ("id_grand_prix", "id_pilote", "id_lap")
);

CREATE TABLE "status" (
  "id_statu" int UNIQUE NOT NULL,
  "libelle_statu" varchar(255) NOT NULL,
  PRIMARY KEY ("id_statu")
);

CREATE TABLE "users" (
  "id_user" SERIAL UNIQUE NOT NULL,
  "nom_user" varchar(255) NOT NULL,
  "mdp_user" varchar(255) NOT NULL,
  "role" varchar(255) NOT NULL,
  PRIMARY KEY ("id_user")
);

ALTER TABLE "status" ADD FOREIGN KEY ("id_statu") REFERENCES "resultats_laps" ("id_statu") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "pays" ADD FOREIGN KEY ("id_pays") REFERENCES "pilotes" ("id_pays") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "pays" ADD FOREIGN KEY ("id_pays") REFERENCES "ecuries" ("id_pays") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "circuits" ADD FOREIGN KEY ("id_pays") REFERENCES "pays" ("id_pays") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "reglementations" ADD FOREIGN KEY ("id_reglementation") REFERENCES "saisons" ("id_reglementation") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "saisons" ADD FOREIGN KEY ("id_saison") REFERENCES "grand_prix" ("id_saison") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "grand_prix" ADD FOREIGN KEY ("id_grand_prix") REFERENCES "resultats_laps" ("id_grand_prix") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "circuits" ADD FOREIGN KEY ("id_circuit") REFERENCES "grand_prix" ("id_circuit") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "ecuries" ADD FOREIGN KEY ("id_ecurie") REFERENCES "resultats_laps" ("id_ecurie") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;

ALTER TABLE "pilotes" ADD FOREIGN KEY ("id_pilote") REFERENCES "resultats_laps" ("id_pilote") ON DELETE NO ACTION ON UPDATE NO ACTION DEFERRABLE INITIALLY IMMEDIATE;
