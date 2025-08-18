-- MySQL dump 10.13  Distrib 8.0.43, for Linux (x86_64)
--
-- Host: localhost    Database: smart_parking
-- ------------------------------------------------------
-- Server version	8.0.43-0ubuntu0.22.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `car`
--

DROP TABLE IF EXISTS `car`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `car` (
  `car_number` varchar(20) COLLATE utf8mb4_general_ci NOT NULL,
  `created_at` datetime DEFAULT NULL,
  `current_spot_id` int DEFAULT NULL,
  PRIMARY KEY (`car_number`),
  KEY `current_spot_id` (`current_spot_id`),
  CONSTRAINT `car_ibfk_1` FOREIGN KEY (`current_spot_id`) REFERENCES `parking_spot` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `car`
--

LOCK TABLES `car` WRITE;
/*!40000 ALTER TABLE `car` DISABLE KEYS */;
INSERT INTO `car` VALUES ('123가4567','2025-08-17 09:11:39',5),('14바3100','2025-08-17 09:34:53',8),('16러4730','2025-08-13 18:18:42',4),('66보5379','2025-08-13 18:40:02',6);
/*!40000 ALTER TABLE `car` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `car_log`
--

DROP TABLE IF EXISTS `car_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `car_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `car_number` varchar(20) COLLATE utf8mb4_general_ci NOT NULL,
  `spot_id` int NOT NULL,
  `action_type` varchar(10) COLLATE utf8mb4_general_ci NOT NULL,
  `message` varchar(100) COLLATE utf8mb4_general_ci DEFAULT NULL,
  `created_at` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `spot_id` (`spot_id`),
  CONSTRAINT `car_log_ibfk_1` FOREIGN KEY (`spot_id`) REFERENCES `parking_spot` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=868 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `car_log`
--

LOCK TABLES `car_log` WRITE;
/*!40000 ALTER TABLE `car_log` DISABLE KEYS */;
INSERT INTO `car_log` VALUES (685,'16러4730',4,'entry','carry-commit','2025-08-13 18:18:47'),(686,'66보5379',6,'entry','carry-commit','2025-08-13 18:40:15'),(687,'14바3100',8,'entry','carry-commit','2025-08-13 19:19:27'),(688,'123가4567',5,'entry','carry-commit','2025-08-13 19:22:41'),(689,'14바3100',9,'move','C2 → C3','2025-08-13 19:23:56'),(690,'123가4567',5,'exit','carry-commit','2025-08-13 19:24:24'),(691,'14바3100',8,'move','C3 → C2','2025-08-13 19:35:03'),(692,'123가4567',5,'entry','carry-commit','2025-08-13 19:49:54'),(693,'14바3100',9,'move','C2 → C3','2025-08-13 19:50:41'),(694,'14바3100',8,'move','C3 → C2','2025-08-13 19:52:08'),(695,'14바3100',9,'move','C2 → C3','2025-08-13 19:57:07'),(696,'123가4567',5,'exit','carry-commit','2025-08-13 19:57:36'),(697,'14바3100',8,'move','C3 → C2','2025-08-13 20:03:45'),(698,'123가4567',5,'entry','carry-commit','2025-08-13 20:07:15'),(699,'14바3100',9,'move','C2 → C3','2025-08-13 20:08:47'),(700,'123가4567',5,'exit','carry-commit','2025-08-13 20:09:15'),(701,'14바3100',8,'move','C3 → C2','2025-08-13 20:11:24'),(702,'123가4567',5,'entry','carry-commit','2025-08-13 20:13:24'),(703,'14바3100',9,'move','C2 → C3','2025-08-13 20:16:18'),(704,'123가4567',5,'exit','carry-commit','2025-08-13 20:16:25'),(705,'14바3100',8,'move','C3 → C2','2025-08-13 20:18:45'),(706,'123가4567',5,'entry','carry-commit','2025-08-13 20:23:27'),(707,'14바3100',9,'move','C2 → C3','2025-08-13 20:24:48'),(708,'123가4567',5,'exit','carry-commit','2025-08-13 20:25:17'),(709,'14바3100',8,'move','C3 → C2','2025-08-13 20:27:20'),(710,'123가4567',5,'entry','carry-commit','2025-08-13 20:33:47'),(711,'14바3100',9,'move','C2 → C3','2025-08-13 20:34:22'),(712,'123가4567',5,'exit','carry-commit','2025-08-13 20:34:50'),(713,'14바3100',8,'move','C3 → C2','2025-08-13 22:29:27'),(714,'123가4567',5,'entry','carry-commit','2025-08-13 22:30:05'),(715,'14바3100',9,'move','C2 → C3','2025-08-13 22:30:21'),(716,'123가4567',5,'exit','carry-commit','2025-08-13 22:30:41'),(717,'14바3100',8,'move','C3 → C2','2025-08-13 22:31:28'),(718,'123가4567',5,'entry','carry-commit','2025-08-13 22:43:02'),(719,'14바3100',9,'move','C2 → C3','2025-08-13 22:43:22'),(720,'123가4567',5,'exit','carry-commit','2025-08-13 22:43:42'),(721,'14바3100',8,'move','C3 → C2','2025-08-13 22:44:13'),(722,'123가4567',5,'entry','carry-commit','2025-08-13 22:44:45'),(723,'14바3100',9,'move','C2 → C3','2025-08-13 22:44:57'),(724,'123가4567',5,'exit','carry-commit','2025-08-13 22:45:16'),(725,'14바3100',8,'move','C3 → C2','2025-08-13 22:45:47'),(726,'123가4567',5,'entry','carry-commit','2025-08-13 23:02:50'),(727,'14바3100',9,'move','C2 → C3','2025-08-13 23:03:28'),(728,'123가4567',5,'exit','carry-commit','2025-08-13 23:03:35'),(729,'14바3100',8,'move','C3 → C2','2025-08-13 23:04:34'),(730,'123가4567',5,'entry','carry-commit','2025-08-13 23:07:02'),(731,'14바3100',9,'move','C2 → C3','2025-08-13 23:07:27'),(732,'123가4567',5,'exit','carry-commit','2025-08-13 23:07:47'),(733,'14바3100',8,'move','C3 → C2','2025-08-13 23:08:27'),(734,'123가4567',5,'entry','carry-commit','2025-08-13 23:15:30'),(735,'14바3100',9,'move','C2 → C3','2025-08-13 23:16:03'),(736,'123가4567',5,'exit','carry-commit','2025-08-13 23:16:19'),(737,'14바3100',8,'move','C3 → C2','2025-08-13 23:17:55'),(738,'123가4567',5,'entry','carry-commit','2025-08-13 23:46:23'),(739,'14바3100',9,'move','C2 → C3','2025-08-13 23:46:41'),(740,'123가4567',5,'exit','carry-commit','2025-08-13 23:46:58'),(741,'14바3100',8,'move','C3 → C2','2025-08-13 23:47:26'),(742,'123가4567',5,'entry','carry-commit','2025-08-13 23:48:07'),(743,'14바3100',9,'move','C2 → C3','2025-08-13 23:48:31'),(744,'123가4567',5,'exit','carry-commit','2025-08-13 23:48:48'),(745,'14바3100',8,'move','C3 → C2','2025-08-13 23:49:14'),(746,'123가4567',5,'entry','carry-commit','2025-08-13 23:49:44'),(747,'14바3100',9,'move','C2 → C3','2025-08-13 23:49:58'),(748,'123가4567',5,'exit','carry-commit','2025-08-13 23:50:15'),(749,'14바3100',8,'move','C3 → C2','2025-08-13 23:50:43'),(750,'123가4567',5,'entry','carry-commit','2025-08-13 23:51:44'),(751,'14바3100',9,'move','C2 → C3','2025-08-13 23:52:00'),(752,'123가4567',5,'exit','carry-commit','2025-08-13 23:52:17'),(753,'14바3100',8,'move','C3 → C2','2025-08-13 23:53:24'),(754,'123가4567',5,'entry','carry-commit','2025-08-14 09:03:45'),(755,'14바3100',9,'move','C2 → C3','2025-08-14 09:04:01'),(756,'123가4567',5,'exit','carry-commit','2025-08-14 09:04:18'),(757,'14바3100',8,'move','C3 → C2','2025-08-14 09:04:47'),(758,'123가4567',5,'entry','carry-commit','2025-08-14 11:28:54'),(759,'14바3100',9,'move','C2 → C3','2025-08-14 11:29:30'),(760,'123가4567',5,'exit','carry-commit','2025-08-14 11:29:47'),(761,'14바3100',8,'move','C3 → C2','2025-08-14 11:30:30'),(762,'123가4567',5,'entry','carry-commit','2025-08-14 11:31:08'),(763,'14바3100',9,'move','C2 → C3','2025-08-14 11:31:36'),(764,'123가4567',5,'exit','carry-commit','2025-08-14 11:31:53'),(765,'14바3100',8,'move','C3 → C2','2025-08-14 11:32:24'),(766,'123가4567',5,'entry','carry-commit','2025-08-14 12:45:01'),(767,'14바3100',9,'move','C2 → C3','2025-08-14 12:46:39'),(768,'123가4567',5,'exit','carry-commit','2025-08-14 12:46:56'),(769,'123가4567',5,'entry','carry-commit','2025-08-14 12:53:53'),(770,'14바3100',8,'move','C3 → C2','2025-08-14 12:54:08'),(771,'14바3100',9,'move','C2 → C3','2025-08-14 12:54:36'),(772,'123가4567',5,'exit','carry-commit','2025-08-14 12:54:54'),(773,'14바3100',8,'move','C3 → C2','2025-08-14 12:55:45'),(774,'123가4567',5,'entry','carry-commit','2025-08-14 12:56:46'),(775,'14바3100',9,'move','C2 → C3','2025-08-14 12:57:25'),(776,'123가4567',5,'exit','carry-commit','2025-08-14 12:57:44'),(777,'14바3100',8,'move','C3 → C2','2025-08-14 12:58:29'),(778,'123가4567',5,'entry','carry-commit','2025-08-14 12:59:51'),(779,'14바3100',9,'move','C2 → C3','2025-08-14 13:00:39'),(780,'123가4567',5,'exit','carry-commit','2025-08-14 13:00:58'),(781,'14바3100',8,'move','C3 → C2','2025-08-14 13:01:47'),(782,'123가4567',5,'entry','carry-commit','2025-08-14 13:02:35'),(783,'14바3100',9,'move','C2 → C3','2025-08-14 13:04:24'),(784,'123가4567',5,'exit','carry-commit','2025-08-14 13:04:43'),(785,'14바3100',8,'move','C3 → C2','2025-08-14 13:05:15'),(786,'123가4567',5,'entry','carry-commit','2025-08-14 13:05:46'),(787,'14바3100',9,'move','C2 → C3','2025-08-14 13:05:57'),(788,'123가4567',5,'exit','carry-commit','2025-08-14 13:06:16'),(789,'14바3100',8,'move','C3 → C2','2025-08-14 13:06:48'),(790,'123가4567',5,'entry','carry-commit','2025-08-14 13:59:28'),(791,'14바3100',9,'move','C2 → C3','2025-08-14 14:00:11'),(792,'123가4567',5,'exit','carry-commit','2025-08-14 14:00:30'),(793,'14바3100',8,'move','C3 → C2','2025-08-14 14:01:00'),(794,'123가4567',5,'entry','carry-commit','2025-08-14 14:34:59'),(795,'14바3100',9,'move','C2 → C3','2025-08-14 14:35:12'),(796,'123가4567',5,'exit','carry-commit','2025-08-14 14:35:28'),(797,'14바3100',8,'move','C3 → C2','2025-08-14 14:42:03'),(798,'123가4567',5,'entry','carry-commit','2025-08-14 14:59:19'),(799,'14바3100',9,'move','C2 → C3','2025-08-14 14:59:38'),(800,'123가4567',5,'exit','carry-commit','2025-08-14 14:59:57'),(801,'14바3100',8,'move','C3 → C2','2025-08-14 15:04:10'),(802,'123가4567',5,'entry','carry-commit','2025-08-14 16:53:16'),(803,'14바3100',9,'move','C2 → C3','2025-08-14 16:54:13'),(804,'123가4567',5,'exit','carry-commit','2025-08-14 16:54:31'),(805,'14바3100',8,'move','C3 → C2','2025-08-14 16:55:08'),(806,'123가4567',5,'entry','carry-commit','2025-08-15 11:55:37'),(807,'14바3100',9,'move','C2 → C3','2025-08-15 11:55:53'),(808,'123가4567',5,'exit','carry-commit','2025-08-15 11:56:09'),(809,'14바3100',8,'move','C3 → C2','2025-08-15 11:56:44'),(810,'123가4567',5,'entry','carry-commit','2025-08-15 23:13:28'),(811,'14바3100',9,'move','C2 → C3','2025-08-15 23:14:10'),(812,'123가4567',5,'exit','carry-commit','2025-08-15 23:14:29'),(813,'14바3100',8,'move','C3 → C2','2025-08-15 23:16:15'),(814,'16러4730',5,'move','B1 → B2','2025-08-15 23:16:19'),(815,'16러4730',4,'move','B2 → B1','2025-08-15 23:21:57'),(816,'123가4567',5,'entry','carry-commit','2025-08-15 23:22:32'),(817,'123가4567',5,'exit','carry-commit','2025-08-15 23:23:02'),(818,'123가4567',5,'entry','carry-commit','2025-08-15 23:26:10'),(819,'14바3100',9,'move','C2 → C3','2025-08-15 23:30:01'),(820,'123가4567',5,'exit','carry-commit','2025-08-15 23:30:20'),(821,'14바3100',8,'move','C3 → C2','2025-08-15 23:31:03'),(822,'123가4567',5,'entry','carry-commit','2025-08-15 23:31:35'),(823,'14바3100',9,'move','C2 → C3','2025-08-16 13:09:18'),(824,'123가4567',5,'exit','carry-commit','2025-08-16 13:09:37'),(825,'14바3100',8,'move','C3 → C2','2025-08-16 13:10:14'),(826,'123가4567',5,'entry','carry-commit','2025-08-16 13:10:45'),(827,'14바3100',9,'move','C2 → C3','2025-08-16 13:36:17'),(828,'123가4567',5,'exit','carry-commit','2025-08-16 13:36:37'),(829,'14바3100',8,'move','C3 → C2','2025-08-16 13:36:59'),(830,'123가4567',5,'entry','carry-commit','2025-08-16 14:16:07'),(831,'14바3100',9,'move','C2 → C3','2025-08-16 14:16:23'),(832,'123가4567',5,'exit','carry-commit','2025-08-16 14:16:42'),(833,'14바3100',8,'move','C3 → C2','2025-08-16 14:17:13'),(834,'123가4567',5,'entry','carry-commit','2025-08-16 14:18:06'),(835,'14바3100',9,'move','C2 → C3','2025-08-16 14:18:22'),(836,'14바3100',8,'move','C3 → C2','2025-08-16 14:18:44'),(837,'123가4567',5,'exit','carry-commit','2025-08-16 14:19:28'),(838,'123가4567',5,'entry','carry-commit','2025-08-16 14:19:52'),(839,'14바3100',9,'move','C2 → C3','2025-08-16 14:20:03'),(840,'123가4567',5,'exit','carry-commit','2025-08-16 14:20:22'),(841,'14바3100',8,'move','C3 → C2','2025-08-16 14:22:00'),(842,'123가4567',5,'entry','carry-commit','2025-08-16 14:22:32'),(843,'14바3100',9,'move','C2 → C3','2025-08-16 14:23:26'),(844,'123가4567',5,'exit','carry-commit','2025-08-16 14:23:46'),(845,'14바3100',8,'move','C3 → C2','2025-08-16 14:26:54'),(846,'123가4567',5,'entry','carry-commit','2025-08-16 14:27:28'),(847,'14바3100',9,'move','C2 → C3','2025-08-16 14:27:43'),(848,'123가4567',5,'exit','carry-commit','2025-08-16 14:28:20'),(849,'14바3100',8,'move','C3 → C2','2025-08-16 14:49:26'),(850,'123가4567',5,'entry','carry-commit','2025-08-16 14:51:14'),(851,'14바3100',9,'move','C2 → C3','2025-08-16 14:52:02'),(852,'123가4567',5,'exit','carry-commit','2025-08-16 14:52:21'),(853,'14바3100',8,'move','C3 → C2','2025-08-16 14:53:00'),(854,'123가4567',5,'entry','carry-commit','2025-08-16 14:53:55'),(855,'14바3100',9,'move','C2 → C3','2025-08-16 14:54:19'),(856,'123가4567',5,'exit','carry-commit','2025-08-16 14:54:38'),(857,'14바3100',8,'move','C3 → C2','2025-08-16 14:55:13'),(858,'123가4567',5,'entry','carry-commit','2025-08-16 14:58:59'),(859,'14바3100',9,'move','C2 → C3','2025-08-16 14:59:59'),(860,'123가4567',5,'exit','carry-commit','2025-08-16 15:00:18'),(861,'14바3100',8,'move','C3 → C2','2025-08-16 15:00:58'),(862,'123가4567',5,'entry','carry-commit','2025-08-17 09:08:53'),(863,'123가4567',5,'exit','carry-commit','2025-08-17 09:11:09'),(864,'123가4567',5,'entry','carry-commit','2025-08-17 09:11:50'),(865,'14바3100',8,'exit','carry-commit','2025-08-17 09:27:45'),(867,'14바3100',8,'entry','carry-commit','2025-08-17 09:34:53');
/*!40000 ALTER TABLE `car_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `parking_spot`
--

DROP TABLE IF EXISTS `parking_spot`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `parking_spot` (
  `id` int NOT NULL AUTO_INCREMENT,
  `spot_code` varchar(10) COLLATE utf8mb4_general_ci NOT NULL,
  `is_occupied` tinyint(1) NOT NULL,
  `x` int DEFAULT NULL,
  `y` int DEFAULT NULL,
  `robot` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `spot_code` (`spot_code`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `parking_spot`
--

LOCK TABLES `parking_spot` WRITE;
/*!40000 ALTER TABLE `parking_spot` DISABLE KEYS */;
INSERT INTO `parking_spot` VALUES (1,'A1',0,0,1,0),(2,'A2',0,0,2,0),(3,'A3',0,0,3,0),(4,'B1',1,1,1,0),(5,'B2',1,1,2,1),(6,'B3',1,1,3,0),(7,'C1',0,2,1,0),(8,'C2',1,2,2,0),(9,'C3',0,2,3,0),(19,'ENTRY',0,0,0,0),(20,'EXIT',0,2,0,0);
/*!40000 ALTER TABLE `parking_spot` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-08-17 15:56:16
