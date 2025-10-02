dimhogar-- Crear la base de datos
CREATE DATABASE IF NOT EXISTS BaseDatosHogares;
USE BaseDatosHogares;

-- Tabla DimHogar
CREATE TABLE IF NOT EXISTS DimHogar (
    ClaveHogar INT AUTO_INCREMENT PRIMARY KEY,
    IDHogar INT UNIQUE,
    PersonasEnHogar INT,
    Banos INT,
    Habitaciones INT,
    Vehiculos INT,
    Bicicletas INT,
    Motocicletas INT
);

-- Tabla DimUbicacion
CREATE TABLE IF NOT EXISTS DimUbicacion (
    ClaveUbicacion INT AUTO_INCREMENT PRIMARY KEY,
    Macrozona VARCHAR(100),
    RegionAdministrativa VARCHAR(100),
    UNIQUE(Macrozona, RegionAdministrativa)
);

-- Tabla DimTiempo
CREATE TABLE IF NOT EXISTS DimTiempo (
    ClaveTiempo INT AUTO_INCREMENT PRIMARY KEY,
    AñoVehiculoMasNuevo VARCHAR(10) UNIQUE
);

-- Tabla DimIngreso
CREATE TABLE IF NOT EXISTS DimIngreso (
    ClaveIngreso INT AUTO_INCREMENT PRIMARY KEY,
    RangoIngreso VARCHAR(100) UNIQUE
);

-- Tabla DimTenencia
CREATE TABLE IF NOT EXISTS DimTenencia (
    ClaveTenencia INT AUTO_INCREMENT PRIMARY KEY,
    TenenciaHogar VARCHAR(100) UNIQUE
);

-- Tabla DimTipoVivienda
CREATE TABLE IF NOT EXISTS DimTipoVivienda (
    ClaveTipoVivienda INT AUTO_INCREMENT PRIMARY KEY,
    TipoVivienda VARCHAR(100) UNIQUE
);

-- Tabla DimInfraestructura
CREATE TABLE IF NOT EXISTS DimInfraestructura (
    ClaveInfraestructura INT AUTO_INCREMENT PRIMARY KEY,
    SuministroAguaTuberia VARCHAR(100),
    PavimentoCalle VARCHAR(100),
    EspacioEstacionamientoPrivado VARCHAR(100),
    UNIQUE(SuministroAguaTuberia, PavimentoCalle, EspacioEstacionamientoPrivado)
);

-- Tabla DimServicio
CREATE TABLE IF NOT EXISTS DimServicio (
    ClaveServicio INT AUTO_INCREMENT PRIMARY KEY,
    TVCable VARCHAR(100),
    AsistenciaSocial VARCHAR(100),
    UNIQUE(TVCable, AsistenciaSocial)
);

-- Tabla DimTrabajadorDomestico
CREATE TABLE IF NOT EXISTS DimTrabajadorDomestico (
    ClaveTrabajadorDomestico INT AUTO_INCREMENT PRIMARY KEY,
    EstadoTrabajadorDomestico VARCHAR(100) UNIQUE
);

-- Tabla FactGastoHogar
CREATE TABLE IF NOT EXISTS FactGastoHogar (
    IDHecho INT AUTO_INCREMENT PRIMARY KEY,
    ClaveHogar INT,
    ClaveUbicacion INT,
    ClaveTiempo INT,
    ClaveIngreso INT,
    ClaveTenencia INT,
    ClaveTipoVivienda INT,
    ClaveInfraestructura INT,
    ClaveServicio INT,
    ClaveTrabajadorDomestico INT,
    MontoGasto DECIMAL(15,2),
    FOREIGN KEY (ClaveHogar) REFERENCES DimHogar(ClaveHogar),
    FOREIGN KEY (ClaveUbicacion) REFERENCES DimUbicacion(ClaveUbicacion),
    FOREIGN KEY (ClaveTiempo) REFERENCES DimTiempo(ClaveTiempo),
    FOREIGN KEY (ClaveIngreso) REFERENCES DimIngreso(ClaveIngreso),
    FOREIGN KEY (ClaveTenencia) REFERENCES DimTenencia(ClaveTenencia),
    FOREIGN KEY (ClaveTipoVivienda) REFERENCES DimTipoVivienda(ClaveTipoVivienda),
    FOREIGN KEY (ClaveInfraestructura) REFERENCES DimInfraestructura(ClaveInfraestructura),
    FOREIGN KEY (ClaveServicio) REFERENCES DimServicio(ClaveServicio),
    FOREIGN KEY (ClaveTrabajadorDomestico) REFERENCES DimTrabajadorDomestico(ClaveTrabajadorDomestico)
);