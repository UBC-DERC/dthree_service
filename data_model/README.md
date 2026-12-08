# Building the Data Model

The purpose of this Docker container is to build, validate and deploy the `ddlml` data model from its constiuent parts.

The full model is stored in `d3ddlml`, the Docker container builds off the most recent version of the ddlml package, and then runs validation inside the container.

The container output is piped to the screen, and (if successful) the output.yaml file is saved in the `d3ddlml` folder.

The full workflow is:

```bash
docker build -t dthree-data-model ./data_model
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" dthree-data-model \
       data_model/d3ddlml/dairymodel.yaml \
       --docs docs --output data_model/output.yaml
```

On a successful run you wil see:

```text
Wrote data_model/output.yaml and documentation to docs
```

If there are errors or warnings the output will show them:

```text
Reference problems have been found:
  - dairy.cowmilktests constraint 'cow_fk' references (cadid) in 'dairy.cows', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.cows constraint 'damidvalid' references (cadid) in 'dairy.cows', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.datasetidentifiers constraint 'datasetidentifiers_externaldbid_fk' references (externaldatabaseid) in 'dairy.externaldatabases', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.instrumentinstance constraint 'instrumentinbuilding_fk' references (buildingid) in 'dairy.buildings', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.keywords constraint 'keywordsource_fk' references (externaldatabaseid) in 'dairy.externaldatabases', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.milktests constraint 'instrumentinstance_fk' references (instrumentinstanceid) in 'dairy.instrumentinstance', which is not its PRIMARY KEY or a UNIQUE constraint
  - dairy.publicationkeywords constraint 'keyword_fkey' references (keywordid) in 'dairy.keywords', which is not its PRIMARY KEY or a UNIQUE constraint
```

From here the user can edit and manage their data model. This is simply a Docker implementation of the `ddlml` package using the full DERC data model.
