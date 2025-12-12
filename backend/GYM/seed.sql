-- Datos semilla
INSERT INTO users (dni, first_name, last_name, email, password_hash, role) VALUES
('11111111','Admin','Uno','admin1@example.com','password','admin'),
('22222222','Instructor','A','inst1@example.com','password','instructor'),
('33333333','Instructor','B','inst2@example.com','password','instructor');

INSERT INTO classes (title, specialty, capacity, duration_min, price) VALUES
('Entrenamiento Funcional','Funcional',20,60,20.00),
('Yoga','Flexibilidad',15,60,15.00),
('Spinning','Cardio',18,45,12.00);
