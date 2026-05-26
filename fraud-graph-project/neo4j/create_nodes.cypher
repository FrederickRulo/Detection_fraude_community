// create_nodes.cypher — Création des individus (sommets du graphe)

CREATE (:Person {id:'U1',  community:'dealer',   suspect:true,  trust:0.20, name:'U1'})
CREATE (:Person {id:'U2',  community:'dealer',   suspect:true,  trust:0.25, name:'U2'})
CREATE (:Person {id:'U3',  community:'dealer',   suspect:true,  trust:0.22, name:'U3'})
CREATE (:Person {id:'U4',  community:'consumer', suspect:false, trust:0.50, name:'U4'})
CREATE (:Person {id:'U5',  community:'normal',   suspect:false, trust:0.75, name:'U5'})
CREATE (:Person {id:'U6',  community:'supplier', suspect:true,  trust:0.10, name:'U6'})
CREATE (:Person {id:'U7',  community:'consumer', suspect:false, trust:0.45, name:'U7'})
CREATE (:Person {id:'U8',  community:'normal',   suspect:false, trust:0.80, name:'U8'})
CREATE (:Person {id:'U9',  community:'normal',   suspect:false, trust:0.82, name:'U9'})
CREATE (:Person {id:'U10', community:'normal',   suspect:false, trust:0.78, name:'U10'});

// Index pour accélérer les recherches
CREATE INDEX person_id IF NOT EXISTS FOR (p:Person) ON (p.id);
CREATE INDEX person_suspect IF NOT EXISTS FOR (p:Person) ON (p.suspect);
