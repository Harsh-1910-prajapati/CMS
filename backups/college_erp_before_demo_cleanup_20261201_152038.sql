-- MariaDB dump 10.19  Distrib 10.4.27-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: college_erp
-- ------------------------------------------------------
-- Server version	10.4.27-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `activities`
--

DROP TABLE IF EXISTS `activities`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `activities` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned DEFAULT NULL,
  `user_name` varchar(120) DEFAULT NULL,
  `action` varchar(120) NOT NULL,
  `module` varchar(60) NOT NULL,
  `description` text DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_activities_created` (`created_at`),
  KEY `idx_activities_user` (`user_id`),
  CONSTRAINT `fk_activities_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=230 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `activities`
--

LOCK TABLES `activities` WRITE;
/*!40000 ALTER TABLE `activities` DISABLE KEYS */;
INSERT INTO `activities` VALUES (12,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:40:53'),(13,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:40:53'),(14,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:40:53'),(15,NULL,NULL,'Created','Departments','Department #7','127.0.0.1','2026-12-01 14:40:55'),(16,NULL,NULL,'Updated','Departments','Department #7','127.0.0.1','2026-12-01 14:40:55'),(17,NULL,NULL,'Deleted','Departments','Department #7','127.0.0.1','2026-12-01 14:40:55'),(18,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:41:42'),(19,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:41:42'),(20,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:41:42'),(21,NULL,NULL,'Created','Departments','Department #8','127.0.0.1','2026-12-01 14:41:44'),(22,NULL,NULL,'Updated','Departments','Department #8','127.0.0.1','2026-12-01 14:41:44'),(23,NULL,NULL,'Deleted','Departments','Department #8','127.0.0.1','2026-12-01 14:41:44'),(24,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:44:54'),(25,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:44:54'),(26,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:44:54'),(27,NULL,NULL,'Created','Departments','Department #9','127.0.0.1','2026-12-01 14:44:56'),(28,NULL,NULL,'Updated','Departments','Department #9','127.0.0.1','2026-12-01 14:44:56'),(29,NULL,NULL,'Deleted','Departments','Department #9','127.0.0.1','2026-12-01 14:44:56'),(30,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:45:26'),(31,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:45:26'),(32,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:45:26'),(33,NULL,NULL,'Created','Departments','Department #10','127.0.0.1','2026-12-01 14:45:28'),(34,NULL,NULL,'Updated','Departments','Department #10','127.0.0.1','2026-12-01 14:45:28'),(35,NULL,NULL,'Deleted','Departments','Department #10','127.0.0.1','2026-12-01 14:45:28'),(36,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:45:28'),(37,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:45:28'),(38,NULL,NULL,'Created fee record','Fees','Student #1','127.0.0.1','2026-12-01 14:45:28'),(39,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:45:28'),(40,NULL,NULL,'Created','Notices','Notice #7','127.0.0.1','2026-12-01 14:45:28'),(41,NULL,NULL,'Updated','Notices','Notice #7','127.0.0.1','2026-12-01 14:45:28'),(42,NULL,NULL,'Deleted','Notices','Notice #7','127.0.0.1','2026-12-01 14:45:28'),(43,NULL,NULL,'Created','Events','Event #7','127.0.0.1','2026-12-01 14:45:28'),(44,NULL,NULL,'Updated','Events','Event #7','127.0.0.1','2026-12-01 14:45:28'),(45,NULL,NULL,'Deleted','Events','Event #7','127.0.0.1','2026-12-01 14:45:28'),(46,NULL,NULL,'Created','Library','Book #9','127.0.0.1','2026-12-01 14:45:28'),(47,NULL,NULL,'Created','Library','Book #10','127.0.0.1','2026-12-01 14:45:28'),(48,NULL,NULL,'Deleted','Library','Book #9','127.0.0.1','2026-12-01 14:45:28'),(49,NULL,NULL,'Deleted','Library','Book #10','127.0.0.1','2026-12-01 14:45:28'),(50,NULL,NULL,'Created','Complaints','Complaint #6','127.0.0.1','2026-12-01 14:45:28'),(51,NULL,NULL,'Updated','Complaints','Complaint #6','127.0.0.1','2026-12-01 14:45:28'),(52,NULL,NULL,'Deleted','Complaints','Complaint #6','127.0.0.1','2026-12-01 14:45:28'),(53,NULL,NULL,'Created','Assignments','Assignment #7','127.0.0.1','2026-12-01 14:45:28'),(54,NULL,NULL,'Deleted','Assignments','Assignment #7','127.0.0.1','2026-12-01 14:45:28'),(55,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:45:29'),(56,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:45:29'),(57,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:45:29'),(58,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:45:29'),(59,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:46:09'),(60,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:46:09'),(61,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:46:10'),(62,NULL,NULL,'Created','Departments','Department #11','127.0.0.1','2026-12-01 14:46:12'),(63,NULL,NULL,'Updated','Departments','Department #11','127.0.0.1','2026-12-01 14:46:12'),(64,NULL,NULL,'Deleted','Departments','Department #11','127.0.0.1','2026-12-01 14:46:12'),(65,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:46:12'),(66,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:46:12'),(67,NULL,NULL,'Created fee record','Fees','Student #1','127.0.0.1','2026-12-01 14:46:12'),(68,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:46:12'),(69,NULL,NULL,'Created','Notices','Notice #8','127.0.0.1','2026-12-01 14:46:12'),(70,NULL,NULL,'Updated','Notices','Notice #8','127.0.0.1','2026-12-01 14:46:12'),(71,NULL,NULL,'Deleted','Notices','Notice #8','127.0.0.1','2026-12-01 14:46:12'),(72,NULL,NULL,'Created','Events','Event #8','127.0.0.1','2026-12-01 14:46:12'),(73,NULL,NULL,'Updated','Events','Event #8','127.0.0.1','2026-12-01 14:46:12'),(74,NULL,NULL,'Deleted','Events','Event #8','127.0.0.1','2026-12-01 14:46:12'),(75,NULL,NULL,'Created','Library','Book #11','127.0.0.1','2026-12-01 14:46:12'),(76,NULL,NULL,'Created','Library','Book #12','127.0.0.1','2026-12-01 14:46:12'),(77,NULL,NULL,'Deleted','Library','Book #11','127.0.0.1','2026-12-01 14:46:12'),(78,NULL,NULL,'Deleted','Library','Book #12','127.0.0.1','2026-12-01 14:46:12'),(79,NULL,NULL,'Created','Complaints','Complaint #7','127.0.0.1','2026-12-01 14:46:12'),(80,NULL,NULL,'Updated','Complaints','Complaint #7','127.0.0.1','2026-12-01 14:46:12'),(81,NULL,NULL,'Deleted','Complaints','Complaint #7','127.0.0.1','2026-12-01 14:46:12'),(82,NULL,NULL,'Created','Assignments','Assignment #8','127.0.0.1','2026-12-01 14:46:12'),(83,NULL,NULL,'Deleted','Assignments','Assignment #8','127.0.0.1','2026-12-01 14:46:12'),(84,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:46:12'),(85,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:46:12'),(86,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:46:13'),(87,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:46:13'),(88,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:47:07'),(89,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:47:07'),(90,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:47:23'),(91,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:47:23'),(92,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:47:24'),(93,NULL,NULL,'Created','Departments','Department #12','127.0.0.1','2026-12-01 14:47:26'),(94,NULL,NULL,'Updated','Departments','Department #12','127.0.0.1','2026-12-01 14:47:26'),(95,NULL,NULL,'Deleted','Departments','Department #12','127.0.0.1','2026-12-01 14:47:26'),(96,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:47:26'),(97,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:47:26'),(98,NULL,NULL,'Entered marks','Examinations','Exam #1, subject #1','127.0.0.1','2026-12-01 14:47:26'),(99,NULL,NULL,'Created fee record','Fees','Student #1','127.0.0.1','2026-12-01 14:47:26'),(100,NULL,NULL,'Recorded payment','Fees','RCP-20261201-0002','127.0.0.1','2026-12-01 14:47:26'),(101,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:47:26'),(102,NULL,NULL,'Created','Notices','Notice #9','127.0.0.1','2026-12-01 14:47:26'),(103,NULL,NULL,'Updated','Notices','Notice #9','127.0.0.1','2026-12-01 14:47:26'),(104,NULL,NULL,'Deleted','Notices','Notice #9','127.0.0.1','2026-12-01 14:47:26'),(105,NULL,NULL,'Created','Events','Event #9','127.0.0.1','2026-12-01 14:47:26'),(106,NULL,NULL,'Updated','Events','Event #9','127.0.0.1','2026-12-01 14:47:26'),(107,NULL,NULL,'Deleted','Events','Event #9','127.0.0.1','2026-12-01 14:47:26'),(108,NULL,NULL,'Created','Library','Book #13','127.0.0.1','2026-12-01 14:47:26'),(109,NULL,NULL,'Created','Library','Book #14','127.0.0.1','2026-12-01 14:47:26'),(110,NULL,NULL,'Issued book','Library','Book #13 issued to student #1','127.0.0.1','2026-12-01 14:47:26'),(111,NULL,NULL,'Returned book','Library','Issue #7 returned','127.0.0.1','2026-12-01 14:47:26'),(112,NULL,NULL,'Deleted','Library','Book #13','127.0.0.1','2026-12-01 14:47:26'),(113,NULL,NULL,'Deleted','Library','Book #14','127.0.0.1','2026-12-01 14:47:26'),(114,NULL,NULL,'Created','Complaints','Complaint #8','127.0.0.1','2026-12-01 14:47:26'),(115,NULL,NULL,'Updated','Complaints','Complaint #8','127.0.0.1','2026-12-01 14:47:26'),(116,NULL,NULL,'Deleted','Complaints','Complaint #8','127.0.0.1','2026-12-01 14:47:26'),(117,NULL,NULL,'Created','Assignments','Assignment #9','127.0.0.1','2026-12-01 14:47:26'),(118,NULL,NULL,'Deleted','Assignments','Assignment #9','127.0.0.1','2026-12-01 14:47:26'),(119,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:47:26'),(120,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:47:26'),(121,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:47:27'),(122,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:47:27'),(123,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:47:37'),(124,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:47:37'),(125,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:47:37'),(126,NULL,NULL,'Created','Departments','Department #13','127.0.0.1','2026-12-01 14:47:39'),(127,NULL,NULL,'Updated','Departments','Department #13','127.0.0.1','2026-12-01 14:47:39'),(128,NULL,NULL,'Deleted','Departments','Department #13','127.0.0.1','2026-12-01 14:47:39'),(129,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:47:39'),(130,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:47:39'),(131,NULL,NULL,'Entered marks','Examinations','Exam #1, subject #1','127.0.0.1','2026-12-01 14:47:39'),(132,NULL,NULL,'Created fee record','Fees','Student #1','127.0.0.1','2026-12-01 14:47:39'),(133,NULL,NULL,'Recorded payment','Fees','RCP-20261201-0002','127.0.0.1','2026-12-01 14:47:39'),(134,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:47:39'),(135,NULL,NULL,'Created','Notices','Notice #10','127.0.0.1','2026-12-01 14:47:39'),(136,NULL,NULL,'Updated','Notices','Notice #10','127.0.0.1','2026-12-01 14:47:39'),(137,NULL,NULL,'Deleted','Notices','Notice #10','127.0.0.1','2026-12-01 14:47:39'),(138,NULL,NULL,'Created','Events','Event #10','127.0.0.1','2026-12-01 14:47:40'),(139,NULL,NULL,'Updated','Events','Event #10','127.0.0.1','2026-12-01 14:47:40'),(140,NULL,NULL,'Deleted','Events','Event #10','127.0.0.1','2026-12-01 14:47:40'),(141,NULL,NULL,'Created','Library','Book #15','127.0.0.1','2026-12-01 14:47:40'),(142,NULL,NULL,'Created','Library','Book #16','127.0.0.1','2026-12-01 14:47:40'),(143,NULL,NULL,'Issued book','Library','Book #15 issued to student #1','127.0.0.1','2026-12-01 14:47:40'),(144,NULL,NULL,'Returned book','Library','Issue #8 returned','127.0.0.1','2026-12-01 14:47:40'),(145,NULL,NULL,'Deleted','Library','Book #15','127.0.0.1','2026-12-01 14:47:40'),(146,NULL,NULL,'Deleted','Library','Book #16','127.0.0.1','2026-12-01 14:47:40'),(147,NULL,NULL,'Created','Complaints','Complaint #9','127.0.0.1','2026-12-01 14:47:40'),(148,NULL,NULL,'Updated','Complaints','Complaint #9','127.0.0.1','2026-12-01 14:47:40'),(149,NULL,NULL,'Deleted','Complaints','Complaint #9','127.0.0.1','2026-12-01 14:47:40'),(150,NULL,NULL,'Created','Assignments','Assignment #10','127.0.0.1','2026-12-01 14:47:40'),(151,NULL,NULL,'Deleted','Assignments','Assignment #10','127.0.0.1','2026-12-01 14:47:40'),(152,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:47:40'),(153,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:47:40'),(154,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:47:40'),(155,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:47:40'),(157,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:48:34'),(158,NULL,NULL,'Cleared demo data','Settings','458 records','127.0.0.1','2026-12-01 14:48:34'),(159,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:48:45'),(160,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:48:45'),(161,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:48:46'),(162,NULL,NULL,'Created','Departments','Department #18','127.0.0.1','2026-12-01 14:48:47'),(163,NULL,NULL,'Updated','Departments','Department #18','127.0.0.1','2026-12-01 14:48:47'),(164,NULL,NULL,'Deleted','Departments','Department #18','127.0.0.1','2026-12-01 14:48:47'),(165,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:48:48'),(166,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:48:48'),(167,NULL,NULL,'Entered marks','Examinations','Exam #3, subject #19','127.0.0.1','2026-12-01 14:48:48'),(168,NULL,NULL,'Created fee record','Fees','Student #13','127.0.0.1','2026-12-01 14:48:48'),(169,NULL,NULL,'Recorded payment','Fees','RCP-20261201-0002','127.0.0.1','2026-12-01 14:48:48'),(170,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:48:48'),(171,NULL,NULL,'Created','Notices','Notice #17','127.0.0.1','2026-12-01 14:48:48'),(172,NULL,NULL,'Updated','Notices','Notice #17','127.0.0.1','2026-12-01 14:48:48'),(173,NULL,NULL,'Deleted','Notices','Notice #17','127.0.0.1','2026-12-01 14:48:48'),(174,NULL,NULL,'Created','Events','Event #17','127.0.0.1','2026-12-01 14:48:48'),(175,NULL,NULL,'Updated','Events','Event #17','127.0.0.1','2026-12-01 14:48:48'),(176,NULL,NULL,'Deleted','Events','Event #17','127.0.0.1','2026-12-01 14:48:48'),(177,NULL,NULL,'Created','Library','Book #25','127.0.0.1','2026-12-01 14:48:48'),(178,NULL,NULL,'Created','Library','Book #26','127.0.0.1','2026-12-01 14:48:48'),(179,NULL,NULL,'Issued book','Library','Book #25 issued to student #13','127.0.0.1','2026-12-01 14:48:48'),(180,NULL,NULL,'Returned book','Library','Issue #15 returned','127.0.0.1','2026-12-01 14:48:48'),(181,NULL,NULL,'Deleted','Library','Book #25','127.0.0.1','2026-12-01 14:48:48'),(182,NULL,NULL,'Deleted','Library','Book #26','127.0.0.1','2026-12-01 14:48:48'),(183,NULL,NULL,'Created','Complaints','Complaint #15','127.0.0.1','2026-12-01 14:48:48'),(184,NULL,NULL,'Updated','Complaints','Complaint #15','127.0.0.1','2026-12-01 14:48:48'),(185,NULL,NULL,'Deleted','Complaints','Complaint #15','127.0.0.1','2026-12-01 14:48:48'),(186,NULL,NULL,'Created','Assignments','Assignment #17','127.0.0.1','2026-12-01 14:48:48'),(187,NULL,NULL,'Deleted','Assignments','Assignment #17','127.0.0.1','2026-12-01 14:48:48'),(188,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:48:48'),(189,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:48:48'),(190,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:48:48'),(191,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:48:48'),(192,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 14:49:29'),(193,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 14:49:29'),(194,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 14:49:29'),(195,NULL,NULL,'Created','Departments','Department #19','127.0.0.1','2026-12-01 14:49:31'),(196,NULL,NULL,'Updated','Departments','Department #19','127.0.0.1','2026-12-01 14:49:31'),(197,NULL,NULL,'Deleted','Departments','Department #19','127.0.0.1','2026-12-01 14:49:31'),(198,NULL,NULL,'Marked attendance','Attendance','1 records on 2019-01-07','127.0.0.1','2026-12-01 14:49:31'),(199,NULL,NULL,'Marked faculty attendance','Attendance','1 records','127.0.0.1','2026-12-01 14:49:31'),(200,NULL,NULL,'Entered marks','Examinations','Exam #3, subject #19','127.0.0.1','2026-12-01 14:49:31'),(201,NULL,NULL,'Created fee record','Fees','Student #13','127.0.0.1','2026-12-01 14:49:31'),(202,NULL,NULL,'Recorded payment','Fees','RCP-20261201-0002','127.0.0.1','2026-12-01 14:49:31'),(203,NULL,NULL,'Created timetable slot','Timetable','Monday','127.0.0.1','2026-12-01 14:49:32'),(204,NULL,NULL,'Created','Notices','Notice #18','127.0.0.1','2026-12-01 14:49:32'),(205,NULL,NULL,'Updated','Notices','Notice #18','127.0.0.1','2026-12-01 14:49:32'),(206,NULL,NULL,'Deleted','Notices','Notice #18','127.0.0.1','2026-12-01 14:49:32'),(207,NULL,NULL,'Created','Events','Event #18','127.0.0.1','2026-12-01 14:49:32'),(208,NULL,NULL,'Updated','Events','Event #18','127.0.0.1','2026-12-01 14:49:32'),(209,NULL,NULL,'Deleted','Events','Event #18','127.0.0.1','2026-12-01 14:49:32'),(210,NULL,NULL,'Created','Library','Book #27','127.0.0.1','2026-12-01 14:49:32'),(211,NULL,NULL,'Created','Library','Book #28','127.0.0.1','2026-12-01 14:49:32'),(212,NULL,NULL,'Issued book','Library','Book #27 issued to student #13','127.0.0.1','2026-12-01 14:49:32'),(213,NULL,NULL,'Returned book','Library','Issue #16 returned','127.0.0.1','2026-12-01 14:49:32'),(214,NULL,NULL,'Deleted','Library','Book #27','127.0.0.1','2026-12-01 14:49:32'),(215,NULL,NULL,'Deleted','Library','Book #28','127.0.0.1','2026-12-01 14:49:32'),(216,NULL,NULL,'Created','Complaints','Complaint #16','127.0.0.1','2026-12-01 14:49:32'),(217,NULL,NULL,'Updated','Complaints','Complaint #16','127.0.0.1','2026-12-01 14:49:32'),(218,NULL,NULL,'Deleted','Complaints','Complaint #16','127.0.0.1','2026-12-01 14:49:32'),(219,NULL,NULL,'Created','Assignments','Assignment #18','127.0.0.1','2026-12-01 14:49:32'),(220,NULL,NULL,'Deleted','Assignments','Assignment #18','127.0.0.1','2026-12-01 14:49:32'),(221,NULL,NULL,'Created user','Settings','smoketest','127.0.0.1','2026-12-01 14:49:32'),(222,NULL,NULL,'Changed user status','Settings','smoketest -> inactive','127.0.0.1','2026-12-01 14:49:32'),(223,NULL,NULL,'Reset password','Settings','smoketest','127.0.0.1','2026-12-01 14:49:32'),(224,NULL,NULL,'Updated settings','Settings','College profile','127.0.0.1','2026-12-01 14:49:32'),(225,NULL,NULL,'Signed in','Authentication','User admin','127.0.0.1','2026-12-01 15:02:32'),(226,NULL,NULL,'Signed out','Authentication','User admin','127.0.0.1','2026-12-01 15:08:01'),(227,NULL,NULL,'Signed in','Authentication','User student1','127.0.0.1','2026-12-01 15:08:15'),(228,NULL,NULL,'Signed out','Authentication','User student1','127.0.0.1','2026-12-01 15:09:41'),(229,NULL,NULL,'Signed in','Authentication','User faculty1','127.0.0.1','2026-12-01 15:10:03');
/*!40000 ALTER TABLE `activities` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `assignments`
--

DROP TABLE IF EXISTS `assignments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `assignments` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `description` text DEFAULT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `faculty_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `due_date` date NOT NULL,
  `max_marks` decimal(6,2) NOT NULL DEFAULT 100.00,
  `attachment_path` varchar(255) DEFAULT NULL,
  `status` enum('draft','published','closed') NOT NULL DEFAULT 'published',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_assignments_subject` (`subject_id`),
  KEY `idx_assignments_due` (`due_date`),
  KEY `fk_assignments_faculty` (`faculty_id`),
  KEY `fk_assignments_course` (`course_id`),
  CONSTRAINT `fk_assignments_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_assignments_faculty` FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_assignments_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `assignments`
--

LOCK TABLES `assignments` WRITE;
/*!40000 ALTER TABLE `assignments` DISABLE KEYS */;
INSERT INTO `assignments` VALUES (11,'Data Structures Lab Sheet 1','Data Structures Lab Sheet 1. Submit through the college portal.',20,6,7,1,'2026-11-27',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(12,'DBMS Normalisation Exercise','DBMS Normalisation Exercise. Submit through the college portal.',21,6,7,1,'2026-12-04',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(13,'C Programming Assignment','C Programming Assignment. Submit through the college portal.',19,6,7,1,'2026-11-21',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(14,'Web Technologies Mini Project','Web Technologies Mini Project. Submit through the college portal.',26,7,7,2,'2026-12-09',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(15,'Operating Systems Quiz','Operating Systems Quiz. Submit through the college portal.',24,7,7,2,'2026-11-29',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(16,'Software Engineering Case Study','Software Engineering Case Study. Submit through the college portal.',27,6,7,3,'2026-12-13',100.00,NULL,'published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `assignments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `attendance`
--

DROP TABLE IF EXISTS `attendance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `attendance` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` int(10) unsigned NOT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `faculty_id` int(10) unsigned DEFAULT NULL,
  `class_date` date NOT NULL,
  `status` enum('present','absent','late') NOT NULL DEFAULT 'present',
  `remarks` varchar(255) DEFAULT NULL,
  `marked_by` int(10) unsigned DEFAULT NULL,
  `marked_at` datetime NOT NULL DEFAULT current_timestamp(),
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_attendance` (`student_id`,`subject_id`,`class_date`),
  KEY `idx_attendance_date` (`class_date`),
  KEY `idx_attendance_subject` (`subject_id`,`class_date`),
  KEY `idx_attendance_student` (`student_id`,`class_date`),
  KEY `fk_attendance_faculty` (`faculty_id`),
  KEY `fk_attendance_markedby` (`marked_by`),
  CONSTRAINT `fk_attendance_faculty` FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_attendance_markedby` FOREIGN KEY (`marked_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_attendance_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_attendance_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=359 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `attendance`
--

LOCK TABLES `attendance` WRITE;
/*!40000 ALTER TABLE `attendance` DISABLE KEYS */;
INSERT INTO `attendance` VALUES (181,13,19,6,'2026-11-19','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(182,14,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(183,15,19,6,'2026-11-19','absent',NULL,1,'2026-12-01 14:48:39',1),(184,16,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(185,17,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(186,18,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(187,19,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(188,20,19,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(189,13,20,6,'2026-11-19','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(190,14,20,6,'2026-11-19','absent',NULL,1,'2026-12-01 14:48:39',1),(191,15,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(192,16,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(193,17,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(194,18,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(195,19,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(196,20,20,6,'2026-11-19','present',NULL,1,'2026-12-01 14:48:39',1),(197,13,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(198,14,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(199,15,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(200,16,19,6,'2026-11-20','absent',NULL,1,'2026-12-01 14:48:39',1),(201,17,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(202,18,19,6,'2026-11-20','late',NULL,1,'2026-12-01 14:48:39',1),(203,19,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(204,20,19,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(205,13,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(206,14,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(207,15,20,6,'2026-11-20','absent',NULL,1,'2026-12-01 14:48:39',1),(208,16,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(209,17,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(210,18,20,6,'2026-11-20','late',NULL,1,'2026-12-01 14:48:39',1),(211,19,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(212,20,20,6,'2026-11-20','present',NULL,1,'2026-12-01 14:48:39',1),(213,13,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(214,14,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(215,15,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(216,16,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(217,17,19,6,'2026-11-21','absent',NULL,1,'2026-12-01 14:48:39',1),(218,18,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(219,19,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(220,20,19,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(221,13,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(222,14,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(223,15,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(224,16,20,6,'2026-11-21','absent',NULL,1,'2026-12-01 14:48:39',1),(225,17,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(226,18,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(227,19,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(228,20,20,6,'2026-11-21','present',NULL,1,'2026-12-01 14:48:39',1),(229,13,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(230,14,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(231,15,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(232,16,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(233,17,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(234,18,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(235,19,19,6,'2026-11-23','absent',NULL,1,'2026-12-01 14:48:39',1),(236,20,19,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(237,13,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(238,14,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(239,15,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(240,16,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(241,17,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(242,18,20,6,'2026-11-23','absent',NULL,1,'2026-12-01 14:48:39',1),(243,19,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(244,20,20,6,'2026-11-23','present',NULL,1,'2026-12-01 14:48:39',1),(245,13,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(246,14,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(247,15,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(248,16,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(249,17,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(250,18,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(251,19,19,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(252,20,19,6,'2026-11-24','absent',NULL,1,'2026-12-01 14:48:39',1),(253,13,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(254,14,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(255,15,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(256,16,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(257,17,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(258,18,20,6,'2026-11-24','present',NULL,1,'2026-12-01 14:48:39',1),(259,19,20,6,'2026-11-24','absent',NULL,1,'2026-12-01 14:48:39',1),(260,20,20,6,'2026-11-24','late',NULL,1,'2026-12-01 14:48:39',1),(261,13,19,6,'2026-11-25','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(262,14,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(263,15,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(264,16,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(265,17,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(266,18,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(267,19,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(268,20,19,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(269,13,20,6,'2026-11-25','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(270,14,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(271,15,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(272,16,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(273,17,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(274,18,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(275,19,20,6,'2026-11-25','present',NULL,1,'2026-12-01 14:48:39',1),(276,20,20,6,'2026-11-25','absent',NULL,1,'2026-12-01 14:48:39',1),(277,13,19,6,'2026-11-26','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(278,14,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(279,15,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(280,16,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(281,17,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(282,18,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(283,19,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(284,20,19,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(285,13,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(286,14,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(287,15,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(288,16,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(289,17,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(290,18,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(291,19,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(292,20,20,6,'2026-11-26','present',NULL,1,'2026-12-01 14:48:39',1),(293,13,19,6,'2026-11-27','late',NULL,1,'2026-12-01 14:48:39',1),(294,14,19,6,'2026-11-27','absent',NULL,1,'2026-12-01 14:48:39',1),(295,15,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(296,16,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(297,17,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(298,18,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(299,19,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(300,20,19,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(301,13,20,6,'2026-11-27','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(302,14,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(303,15,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(304,16,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(305,17,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(306,18,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(307,19,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(308,20,20,6,'2026-11-27','present',NULL,1,'2026-12-01 14:48:39',1),(309,13,19,6,'2026-11-28','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(310,14,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(311,15,19,6,'2026-11-28','absent',NULL,1,'2026-12-01 14:48:39',1),(312,16,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(313,17,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(314,18,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(315,19,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(316,20,19,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(317,13,20,6,'2026-11-28','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(318,14,20,6,'2026-11-28','absent',NULL,1,'2026-12-01 14:48:39',1),(319,15,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(320,16,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(321,17,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(322,18,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(323,19,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(324,20,20,6,'2026-11-28','present',NULL,1,'2026-12-01 14:48:39',1),(325,13,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(326,14,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(327,15,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(328,16,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(329,17,19,6,'2026-11-30','absent',NULL,1,'2026-12-01 14:48:39',1),(330,18,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(331,19,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(332,20,19,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(333,13,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(334,14,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(335,15,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(336,16,20,6,'2026-11-30','absent',NULL,1,'2026-12-01 14:48:39',1),(337,17,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(338,18,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(339,19,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(340,20,20,6,'2026-11-30','present',NULL,1,'2026-12-01 14:48:39',1),(341,13,19,6,'2026-12-01','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(342,14,19,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(343,15,19,6,'2026-12-01','late',NULL,1,'2026-12-01 14:48:39',1),(344,16,19,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(345,17,19,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(346,18,19,6,'2026-12-01','absent',NULL,1,'2026-12-01 14:48:39',1),(347,19,19,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(348,20,19,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(349,13,20,6,'2026-12-01','absent','Needs follow-up',1,'2026-12-01 14:48:39',1),(350,14,20,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(351,15,20,6,'2026-12-01','late',NULL,1,'2026-12-01 14:48:39',1),(352,16,20,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(353,17,20,6,'2026-12-01','absent',NULL,1,'2026-12-01 14:48:39',1),(354,18,20,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(355,19,20,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1),(356,20,20,6,'2026-12-01','present',NULL,1,'2026-12-01 14:48:39',1);
/*!40000 ALTER TABLE `attendance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `book_issues`
--

DROP TABLE IF EXISTS `book_issues`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `book_issues` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `book_id` int(10) unsigned NOT NULL,
  `student_id` int(10) unsigned NOT NULL,
  `issue_date` date NOT NULL,
  `due_date` date NOT NULL,
  `return_date` date DEFAULT NULL,
  `fine_amount` decimal(8,2) NOT NULL DEFAULT 0.00,
  `status` enum('issued','returned','lost') NOT NULL DEFAULT 'issued',
  `issued_by` int(10) unsigned DEFAULT NULL,
  `remarks` text DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_issues_book` (`book_id`),
  KEY `idx_issues_student` (`student_id`),
  KEY `idx_issues_status` (`status`),
  KEY `fk_issues_by` (`issued_by`),
  CONSTRAINT `fk_issues_book` FOREIGN KEY (`book_id`) REFERENCES `library_books` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_issues_by` FOREIGN KEY (`issued_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_issues_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `book_issues`
--

LOCK TABLES `book_issues` WRITE;
/*!40000 ALTER TABLE `book_issues` DISABLE KEYS */;
INSERT INTO `book_issues` VALUES (9,17,13,'2026-11-11','2026-12-06',NULL,0.00,'issued',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(10,18,14,'2026-11-13','2026-12-08',NULL,0.00,'issued',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(11,19,15,'2026-11-15','2026-12-10',NULL,0.00,'issued',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(12,20,16,'2026-11-17','2026-12-12',NULL,0.00,'issued',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(13,21,17,'2026-11-19','2026-11-28','2026-11-30',10.00,'returned',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(14,22,18,'2026-11-21','2026-11-28','2026-11-30',10.00,'returned',1,'Demo issue record',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `book_issues` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `complaints`
--

DROP TABLE IF EXISTS `complaints`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `complaints` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` int(10) unsigned NOT NULL,
  `category` enum('academic','hostel','library','fees','faculty','other') NOT NULL DEFAULT 'other',
  `subject` varchar(200) NOT NULL,
  `description` text NOT NULL,
  `priority` enum('low','medium','high') NOT NULL DEFAULT 'medium',
  `status` enum('open','in_progress','resolved','closed') NOT NULL DEFAULT 'open',
  `admin_response` text DEFAULT NULL,
  `resolved_at` datetime DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_complaints_student` (`student_id`),
  KEY `idx_complaints_status` (`status`),
  CONSTRAINT `fk_complaints_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `complaints`
--

LOCK TABLES `complaints` WRITE;
/*!40000 ALTER TABLE `complaints` DISABLE KEYS */;
INSERT INTO `complaints` VALUES (10,14,'academic','Lab equipment in the CSE lab needs repair.','Lab equipment in the CSE lab needs repair. Please look into this at the earliest.','high','open',NULL,NULL,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(11,17,'library','Requested book is not available on the shelf.','Requested book is not available on the shelf. Please look into this at the earliest.','medium','in_progress',NULL,NULL,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(12,13,'fees','Fee payment receipt is not visible in the portal.','Fee payment receipt is not visible in the portal. Please look into this at the earliest.','medium','resolved','Thank you. The matter has been reviewed and resolved.','2026-11-28 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(13,19,'hostel','Room lighting needs attention.','Room lighting needs attention. Please look into this at the earliest.','low','open',NULL,NULL,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(14,15,'faculty','Request for extra doubt-clearing session.','Request for extra doubt-clearing session. Please look into this at the earliest.','low','closed','Thank you. The matter has been reviewed and resolved.','2026-11-26 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `complaints` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `courses`
--

DROP TABLE IF EXISTS `courses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `courses` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `name` varchar(120) NOT NULL,
  `degree_type` varchar(40) NOT NULL DEFAULT 'Bachelor',
  `duration_years` tinyint(3) unsigned NOT NULL DEFAULT 3,
  `department_id` int(10) unsigned NOT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_courses_code` (`code`),
  KEY `idx_courses_department` (`department_id`),
  CONSTRAINT `fk_courses_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `courses`
--

LOCK TABLES `courses` WRITE;
/*!40000 ALTER TABLE `courses` DISABLE KEYS */;
INSERT INTO `courses` VALUES (7,'BCA','Bachelor of Computer Applications','Bachelor',3,14,1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(8,'BCS','B.Tech Computer Science & Engineering','Bachelor',4,14,1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(9,'BECE','B.Tech Electronics & Communication','Bachelor',4,15,1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(10,'BME','B.Tech Mechanical Engineering','Bachelor',4,16,1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(11,'BBA','Bachelor of Business Administration','Bachelor',3,17,1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(12,'MCA','Master of Computer Applications','Master',2,14,1,'2026-12-01 14:48:35','2026-12-01 14:48:35');
/*!40000 ALTER TABLE `courses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `departments`
--

DROP TABLE IF EXISTS `departments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `departments` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `name` varchar(120) NOT NULL,
  `hod_name` varchar(120) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_departments_code` (`code`),
  KEY `idx_departments_name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `departments`
--

LOCK TABLES `departments` WRITE;
/*!40000 ALTER TABLE `departments` DISABLE KEYS */;
INSERT INTO `departments` VALUES (14,'CSE','Computer Science & Engineering','Dr. Meera Iyer','Programs in computing, software engineering and data science.',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(15,'ECE','Electronics & Communication','Prof. Rajesh Menon','Electronics, embedded systems and communication networks.',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(16,'ME','Mechanical Engineering','Dr. Anil Verma','Design, manufacturing and thermal engineering.',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(17,'MGMT','School of Management','Dr. Priya Nair','Business administration, accounting and entrepreneurship.',1,'2026-12-01 14:48:35','2026-12-01 14:48:35');
/*!40000 ALTER TABLE `departments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `enrollments`
--

DROP TABLE IF EXISTS `enrollments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `enrollments` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `academic_year` varchar(20) NOT NULL,
  `status` enum('enrolled','completed','dropped') NOT NULL DEFAULT 'enrolled',
  `enrolled_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_enrollment` (`student_id`,`course_id`,`semester`,`academic_year`),
  KEY `idx_enrollments_course` (`course_id`,`semester`),
  CONSTRAINT `fk_enrollments_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_enrollments_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `enrollments`
--

LOCK TABLES `enrollments` WRITE;
/*!40000 ALTER TABLE `enrollments` DISABLE KEYS */;
INSERT INTO `enrollments` VALUES (13,13,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(14,14,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(15,15,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(16,16,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(17,17,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(18,18,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(19,19,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(20,20,7,1,'2026-27','enrolled','2026-12-01 14:48:39'),(21,21,7,3,'2026-27','enrolled','2026-12-01 14:48:39'),(22,22,7,3,'2026-27','enrolled','2026-12-01 14:48:39'),(23,23,9,1,'2026-27','enrolled','2026-12-01 14:48:39'),(24,24,11,1,'2026-27','enrolled','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `enrollments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `events`
--

DROP TABLE IF EXISTS `events`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `events` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `description` text DEFAULT NULL,
  `category` enum('academic','cultural','sports','workshop','holiday') NOT NULL DEFAULT 'academic',
  `event_date` date NOT NULL,
  `end_date` date DEFAULT NULL,
  `start_time` time DEFAULT NULL,
  `venue` varchar(120) DEFAULT NULL,
  `organizer` varchar(120) DEFAULT NULL,
  `status` enum('scheduled','ongoing','completed','cancelled') NOT NULL DEFAULT 'scheduled',
  `created_by` int(10) unsigned DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_events_date` (`event_date`),
  KEY `idx_events_status` (`status`),
  KEY `fk_events_author` (`created_by`),
  CONSTRAINT `fk_events_author` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `events`
--

LOCK TABLES `events` WRITE;
/*!40000 ALTER TABLE `events` DISABLE KEYS */;
INSERT INTO `events` VALUES (11,'Northbridge Tech Fest 2026','Northbridge Tech Fest 2026 is organised for the Northbridge Institute community.','cultural','2026-12-13','2026-12-14','10:00:00','Central Ground','Student Council','scheduled',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(12,'Guest Lecture: Data Science in Industry','Guest Lecture: Data Science in Industry is organised for the Northbridge Institute community.','academic','2026-12-07',NULL,'10:00:00','Seminar Hall A','Department of CSE','scheduled',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(13,'Faculty Development Workshop','Faculty Development Workshop is organised for the Northbridge Institute community.','workshop','2026-12-19',NULL,'10:00:00','Conference Room','Academic Affairs','scheduled',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(14,'Inter-College Sports Meet','Inter-College Sports Meet is organised for the Northbridge Institute community.','sports','2026-12-26','2026-12-27','10:00:00','Sports Complex','Sports Board','scheduled',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(15,'Winter Break Begins','Winter Break Begins is organised for the Northbridge Institute community.','holiday','2027-01-08',NULL,'10:00:00','Campus','Administration','scheduled',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(16,'Freshers Orientation','Freshers Orientation is organised for the Northbridge Institute community.','academic','2026-11-11',NULL,'10:00:00','Auditorium','Student Affairs','completed',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `events` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `exam_subjects`
--

DROP TABLE IF EXISTS `exam_subjects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `exam_subjects` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `exam_id` int(10) unsigned NOT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `exam_date` date NOT NULL,
  `start_time` time NOT NULL DEFAULT '09:00:00',
  `end_time` time NOT NULL DEFAULT '12:00:00',
  `max_marks` decimal(6,2) NOT NULL DEFAULT 100.00,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_exam_subject` (`exam_id`,`subject_id`),
  KEY `idx_es_date` (`exam_date`),
  KEY `fk_es_subject` (`subject_id`),
  CONSTRAINT `fk_es_exam` FOREIGN KEY (`exam_id`) REFERENCES `examinations` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_es_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `exam_subjects`
--

LOCK TABLES `exam_subjects` WRITE;
/*!40000 ALTER TABLE `exam_subjects` DISABLE KEYS */;
INSERT INTO `exam_subjects` VALUES (9,3,19,'2026-11-07','09:00:00','12:00:00',100.00),(10,3,20,'2026-11-08','09:00:00','12:00:00',100.00),(11,3,21,'2026-11-09','09:00:00','12:00:00',100.00),(12,3,22,'2026-11-10','09:00:00','12:00:00',100.00),(13,4,19,'2026-12-15','09:00:00','12:00:00',100.00),(14,4,20,'2026-12-16','09:00:00','12:00:00',100.00),(15,4,21,'2026-12-17','09:00:00','12:00:00',100.00),(16,4,22,'2026-12-18','09:00:00','12:00:00',100.00);
/*!40000 ALTER TABLE `exam_subjects` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `examinations`
--

DROP TABLE IF EXISTS `examinations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `examinations` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(120) NOT NULL,
  `exam_type` enum('internal','midterm','semester','practical') NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `academic_year` varchar(20) NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `description` text DEFAULT NULL,
  `status` enum('scheduled','ongoing','completed','published') NOT NULL DEFAULT 'scheduled',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_exams_course` (`course_id`,`semester`),
  KEY `idx_exams_dates` (`start_date`,`end_date`),
  CONSTRAINT `fk_exams_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `examinations`
--

LOCK TABLES `examinations` WRITE;
/*!40000 ALTER TABLE `examinations` DISABLE KEYS */;
INSERT INTO `examinations` VALUES (3,'Mid Semester Examination - Odd 2026','midterm',7,1,'2026-27','2026-11-07','2026-11-10','Theory examination for first-semester BCA students.','published',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(4,'Internal Assessment - Odd 2026','internal',7,1,'2026-27','2026-12-15','2026-12-18','Scheduled internal assessment for BCA semester 1.','scheduled',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `examinations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `faculty`
--

DROP TABLE IF EXISTS `faculty`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `faculty` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `faculty_id` varchar(20) NOT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `first_name` varchar(80) NOT NULL,
  `last_name` varchar(80) NOT NULL,
  `email` varchar(120) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `gender` enum('male','female','other') DEFAULT NULL,
  `date_of_birth` date DEFAULT NULL,
  `department_id` int(10) unsigned NOT NULL,
  `designation` varchar(80) NOT NULL DEFAULT 'Assistant Professor',
  `qualification` varchar(120) DEFAULT NULL,
  `join_date` date DEFAULT NULL,
  `photo_path` varchar(255) DEFAULT NULL,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_faculty_id` (`faculty_id`),
  UNIQUE KEY `uq_faculty_email` (`email`),
  KEY `idx_faculty_department` (`department_id`),
  KEY `idx_faculty_name` (`last_name`,`first_name`),
  KEY `fk_faculty_user` (`user_id`),
  CONSTRAINT `fk_faculty_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_faculty_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `faculty`
--

LOCK TABLES `faculty` WRITE;
/*!40000 ALTER TABLE `faculty` DISABLE KEYS */;
INSERT INTO `faculty` VALUES (6,'FAC-2026-0001',23,'Riya','Desai','faculty1@northbridge.edu.in','+91 98765 40001','female','1983-04-12',14,'Associate Professor','M.Tech, Ph.D','2019-07-01',NULL,'active',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(7,'FAC-2026-0002',24,'Arjun','Nair','faculty2@northbridge.edu.in','+91 98765 40002','male','1984-05-12',14,'Assistant Professor','M.Tech','2020-07-01',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(8,'FAC-2026-0003',25,'Sanjay','Rao','faculty3@northbridge.edu.in','+91 98765 40003','male','1985-06-12',15,'Professor','M.E., Ph.D','2021-07-01',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(9,'FAC-2026-0004',26,'Kavita','Joshi','faculty4@northbridge.edu.in','+91 98765 40004','female','1986-07-12',17,'Assistant Professor','MBA, Ph.D','2022-07-01',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(10,'FAC-2026-0005',27,'Vikram','Singh','faculty5@northbridge.edu.in','+91 98765 40005','male','1987-08-12',16,'Assistant Professor','M.E.','2023-07-01',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36');
/*!40000 ALTER TABLE `faculty` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `faculty_attendance`
--

DROP TABLE IF EXISTS `faculty_attendance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `faculty_attendance` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `faculty_id` int(10) unsigned NOT NULL,
  `attendance_date` date NOT NULL,
  `status` enum('present','absent','leave') NOT NULL DEFAULT 'present',
  `marked_by` int(10) unsigned DEFAULT NULL,
  `marked_at` datetime NOT NULL DEFAULT current_timestamp(),
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_faculty_attendance` (`faculty_id`,`attendance_date`),
  KEY `idx_fac_att_date` (`attendance_date`),
  KEY `fk_fac_att_markedby` (`marked_by`),
  CONSTRAINT `fk_fac_att_faculty` FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_fac_att_markedby` FOREIGN KEY (`marked_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=118 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `faculty_attendance`
--

LOCK TABLES `faculty_attendance` WRITE;
/*!40000 ALTER TABLE `faculty_attendance` DISABLE KEYS */;
INSERT INTO `faculty_attendance` VALUES (61,6,'2026-11-19','present',1,'2026-12-01 14:48:39',1),(62,7,'2026-11-19','leave',1,'2026-12-01 14:48:39',1),(63,8,'2026-11-19','present',1,'2026-12-01 14:48:39',1),(64,9,'2026-11-19','present',1,'2026-12-01 14:48:39',1),(65,10,'2026-11-19','present',1,'2026-12-01 14:48:39',1),(66,6,'2026-11-20','present',1,'2026-12-01 14:48:39',1),(67,7,'2026-11-20','present',1,'2026-12-01 14:48:39',1),(68,8,'2026-11-20','leave',1,'2026-12-01 14:48:39',1),(69,9,'2026-11-20','present',1,'2026-12-01 14:48:39',1),(70,10,'2026-11-20','present',1,'2026-12-01 14:48:39',1),(71,6,'2026-11-21','present',1,'2026-12-01 14:48:39',1),(72,7,'2026-11-21','present',1,'2026-12-01 14:48:39',1),(73,8,'2026-11-21','present',1,'2026-12-01 14:48:39',1),(74,9,'2026-11-21','leave',1,'2026-12-01 14:48:39',1),(75,10,'2026-11-21','present',1,'2026-12-01 14:48:39',1),(76,6,'2026-11-23','present',1,'2026-12-01 14:48:39',1),(77,7,'2026-11-23','present',1,'2026-12-01 14:48:39',1),(78,8,'2026-11-23','present',1,'2026-12-01 14:48:39',1),(79,9,'2026-11-23','present',1,'2026-12-01 14:48:39',1),(80,10,'2026-11-23','present',1,'2026-12-01 14:48:39',1),(81,6,'2026-11-24','present',1,'2026-12-01 14:48:39',1),(82,7,'2026-11-24','present',1,'2026-12-01 14:48:39',1),(83,8,'2026-11-24','present',1,'2026-12-01 14:48:39',1),(84,9,'2026-11-24','present',1,'2026-12-01 14:48:39',1),(85,10,'2026-11-24','present',1,'2026-12-01 14:48:39',1),(86,6,'2026-11-25','present',1,'2026-12-01 14:48:39',1),(87,7,'2026-11-25','present',1,'2026-12-01 14:48:39',1),(88,8,'2026-11-25','present',1,'2026-12-01 14:48:39',1),(89,9,'2026-11-25','present',1,'2026-12-01 14:48:39',1),(90,10,'2026-11-25','present',1,'2026-12-01 14:48:39',1),(91,6,'2026-11-26','present',1,'2026-12-01 14:48:39',1),(92,7,'2026-11-26','present',1,'2026-12-01 14:48:39',1),(93,8,'2026-11-26','present',1,'2026-12-01 14:48:39',1),(94,9,'2026-11-26','present',1,'2026-12-01 14:48:39',1),(95,10,'2026-11-26','present',1,'2026-12-01 14:48:39',1),(96,6,'2026-11-27','present',1,'2026-12-01 14:48:39',1),(97,7,'2026-11-27','present',1,'2026-12-01 14:48:39',1),(98,8,'2026-11-27','present',1,'2026-12-01 14:48:39',1),(99,9,'2026-11-27','present',1,'2026-12-01 14:48:39',1),(100,10,'2026-11-27','present',1,'2026-12-01 14:48:39',1),(101,6,'2026-11-28','present',1,'2026-12-01 14:48:39',1),(102,7,'2026-11-28','present',1,'2026-12-01 14:48:39',1),(103,8,'2026-11-28','present',1,'2026-12-01 14:48:39',1),(104,9,'2026-11-28','present',1,'2026-12-01 14:48:39',1),(105,10,'2026-11-28','present',1,'2026-12-01 14:48:39',1),(106,6,'2026-11-30','present',1,'2026-12-01 14:48:39',1),(107,7,'2026-11-30','present',1,'2026-12-01 14:48:39',1),(108,8,'2026-11-30','present',1,'2026-12-01 14:48:39',1),(109,9,'2026-11-30','present',1,'2026-12-01 14:48:39',1),(110,10,'2026-11-30','present',1,'2026-12-01 14:48:39',1),(111,6,'2026-12-01','present',1,'2026-12-01 14:48:39',1),(112,7,'2026-12-01','present',1,'2026-12-01 14:48:39',1),(113,8,'2026-12-01','present',1,'2026-12-01 14:48:39',1),(114,9,'2026-12-01','present',1,'2026-12-01 14:48:39',1),(115,10,'2026-12-01','present',1,'2026-12-01 14:48:39',1);
/*!40000 ALTER TABLE `faculty_attendance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `faculty_subjects`
--

DROP TABLE IF EXISTS `faculty_subjects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `faculty_subjects` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `faculty_id` int(10) unsigned NOT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `academic_year` varchar(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_faculty_subject` (`faculty_id`,`subject_id`,`academic_year`),
  KEY `idx_fs_subject` (`subject_id`),
  CONSTRAINT `fk_fs_faculty` FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_fs_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `faculty_subjects`
--

LOCK TABLES `faculty_subjects` WRITE;
/*!40000 ALTER TABLE `faculty_subjects` DISABLE KEYS */;
INSERT INTO `faculty_subjects` VALUES (19,6,19,1,'2026-27'),(20,6,20,1,'2026-27'),(21,6,21,1,'2026-27'),(22,6,22,1,'2026-27'),(23,6,23,2,'2026-27'),(24,6,24,2,'2026-27'),(25,6,25,2,'2026-27'),(26,6,26,2,'2026-27'),(27,6,27,3,'2026-27'),(28,6,28,3,'2026-27'),(29,7,29,1,'2026-27'),(30,7,30,1,'2026-27'),(31,8,31,1,'2026-27'),(32,8,32,1,'2026-27'),(33,9,33,1,'2026-27'),(34,9,34,1,'2026-27'),(35,10,35,1,'2026-27'),(36,6,36,1,'2026-27');
/*!40000 ALTER TABLE `faculty_subjects` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `fees`
--

DROP TABLE IF EXISTS `fees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `fees` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `academic_year` varchar(20) NOT NULL,
  `fee_type` varchar(60) NOT NULL DEFAULT 'Tuition Fee',
  `amount` decimal(10,2) NOT NULL,
  `paid_amount` decimal(10,2) NOT NULL DEFAULT 0.00,
  `due_date` date NOT NULL,
  `status` enum('pending','partial','paid','overdue') NOT NULL DEFAULT 'pending',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_fee` (`student_id`,`semester`,`academic_year`,`fee_type`),
  KEY `idx_fees_status` (`status`),
  KEY `idx_fees_due` (`due_date`),
  CONSTRAINT `fk_fees_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=31 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `fees`
--

LOCK TABLES `fees` WRITE;
/*!40000 ALTER TABLE `fees` DISABLE KEYS */;
INSERT INTO `fees` VALUES (17,13,1,'2026-27','Tuition Fee',45000.00,45000.00,'2026-12-08','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(18,14,1,'2026-27','Tuition Fee',45000.00,45000.00,'2026-12-09','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(19,15,1,'2026-27','Tuition Fee',45000.00,20000.00,'2026-12-10','partial',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(20,16,1,'2026-27','Tuition Fee',45000.00,0.00,'2026-12-11','pending',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(21,17,1,'2026-27','Tuition Fee',45000.00,0.00,'2026-11-26','overdue',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(22,18,1,'2026-27','Tuition Fee',45000.00,45000.00,'2026-12-13','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(23,19,1,'2026-27','Tuition Fee',45000.00,45000.00,'2026-12-14','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(24,20,1,'2026-27','Tuition Fee',45000.00,20000.00,'2026-12-15','partial',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(25,21,3,'2026-27','Tuition Fee',45000.00,0.00,'2026-12-16','pending',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(26,22,3,'2026-27','Tuition Fee',45000.00,0.00,'2026-11-29','overdue',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(27,23,1,'2026-27','Tuition Fee',45000.00,45000.00,'2026-12-18','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(28,24,1,'2026-27','Tuition Fee',42000.00,42000.00,'2026-12-19','paid',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `fees` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `library_books`
--

DROP TABLE IF EXISTS `library_books`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `library_books` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `isbn` varchar(30) DEFAULT NULL,
  `title` varchar(200) NOT NULL,
  `author` varchar(120) NOT NULL,
  `publisher` varchar(120) DEFAULT NULL,
  `category` varchar(80) DEFAULT NULL,
  `quantity` int(10) unsigned NOT NULL DEFAULT 1,
  `available` int(10) unsigned NOT NULL DEFAULT 1,
  `shelf_location` varchar(40) DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_books_isbn` (`isbn`),
  KEY `idx_books_title` (`title`),
  KEY `idx_books_category` (`category`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `library_books`
--

LOCK TABLES `library_books` WRITE;
/*!40000 ALTER TABLE `library_books` DISABLE KEYS */;
INSERT INTO `library_books` VALUES (17,'9780133085167','Clean Code','Robert C. Martin','Prentice Hall','Computer Science',3,2,'A-12',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(18,'9788120345929','Data Structures and Algorithms','A. V. Aho','Pearson','Computer Science',4,3,'A-14',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(19,'9780074623723','Database System Concepts','Silberschatz','McGraw Hill','Computer Science',3,2,'B-02',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(20,'9789353165038','Operating System Concepts','Peter Galvin','Wiley','Computer Science',2,1,'B-04',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(21,'9780132350884','The Pragmatic Programmer','David Thomas','Addison Wesley','Software Engineering',2,2,'C-08',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(22,'9780387954486','Introduction to Algorithms','Thomas Cormen','MIT Press','Algorithms',2,2,'C-10',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(23,'9788173714753','Financial Accounting','R. K. Sharma','Pearson','Management',3,3,'D-06',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(24,'9780198068324','Business Communication','K. K. Sinha','Oxford','Management',2,2,'D-07',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `library_books` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notices`
--

DROP TABLE IF EXISTS `notices`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `notices` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL,
  `category` enum('general','examination','holiday','event','academic') NOT NULL DEFAULT 'general',
  `content` text NOT NULL,
  `attachment_path` varchar(255) DEFAULT NULL,
  `published_at` datetime NOT NULL,
  `expires_at` datetime DEFAULT NULL,
  `audience` enum('all','students','faculty') NOT NULL DEFAULT 'all',
  `status` enum('draft','published','archived') NOT NULL DEFAULT 'published',
  `created_by` int(10) unsigned DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_notices_published` (`published_at`),
  KEY `idx_notices_status` (`status`),
  KEY `fk_notices_author` (`created_by`),
  CONSTRAINT `fk_notices_author` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notices`
--

LOCK TABLES `notices` WRITE;
/*!40000 ALTER TABLE `notices` DISABLE KEYS */;
INSERT INTO `notices` VALUES (11,'Semester Registration Now Open','academic','Students can confirm their semester registration through the student portal until the last date.',NULL,'2026-12-01 14:48:39','2026-12-31 14:48:39','all','published',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(12,'Library Book Return Reminder','general','Please return all borrowed books before the end of the month to avoid late fines.',NULL,'2026-11-29 14:48:39','2026-12-29 14:48:39','students','published',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(13,'Mid Semester Examination Schedule','examination','The revised mid-semester examination schedule has been published in the Examinations module.',NULL,'2026-11-27 14:48:39','2026-12-27 14:48:39','students','published',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(14,'Campus Cleanliness Drive','event','Volunteers are requested to report to the admin office block at 10:00 AM.',NULL,'2026-11-25 14:48:39','2026-12-25 14:48:39','all','published',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(15,'Faculty Meeting on Friday','general','A faculty meeting will be held in the conference hall to review academic progress.',NULL,'2026-11-30 14:48:39','2026-12-30 14:48:39','faculty','published',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(16,'Winter Workshop on Python','event','Draft announcement for the faculty development programme.',NULL,'2026-12-04 14:48:39','2027-01-03 14:48:39','faculty','draft',1,1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `notices` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `payments`
--

DROP TABLE IF EXISTS `payments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `payments` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `receipt_no` varchar(30) NOT NULL,
  `fee_id` int(10) unsigned NOT NULL,
  `student_id` int(10) unsigned NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `method` enum('cash','upi','bank_transfer') NOT NULL,
  `reference_no` varchar(80) DEFAULT NULL,
  `payment_date` date NOT NULL,
  `recorded_by` int(10) unsigned DEFAULT NULL,
  `notes` text DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_payments_receipt` (`receipt_no`),
  KEY `idx_payments_student` (`student_id`),
  KEY `idx_payments_date` (`payment_date`),
  KEY `idx_payments_method` (`method`),
  KEY `fk_payments_fee` (`fee_id`),
  KEY `fk_payments_recordedby` (`recorded_by`),
  CONSTRAINT `fk_payments_fee` FOREIGN KEY (`fee_id`) REFERENCES `fees` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_payments_recordedby` FOREIGN KEY (`recorded_by`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_payments_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payments`
--

LOCK TABLES `payments` WRITE;
/*!40000 ALTER TABLE `payments` DISABLE KEYS */;
INSERT INTO `payments` VALUES (11,'RCP-20261201-0001',17,13,45000.00,'upi','UPI-20260001','2026-12-01',1,'Demo payment record',1,'2026-12-01 14:48:39'),(12,'RCP-20261120-0002',18,14,45000.00,'bank_transfer','BANK_TRANSFER-20260002','2026-11-20',1,'Demo payment record',1,'2026-12-01 14:48:39'),(13,'RCP-20261109-0003',19,15,20000.00,'cash',NULL,'2026-11-09',1,'Demo payment record',1,'2026-12-01 14:48:39'),(14,'RCP-20261007-0006',22,18,45000.00,'cash',NULL,'2026-10-07',1,'Demo payment record',1,'2026-12-01 14:48:39'),(15,'RCP-20260926-0007',23,19,45000.00,'upi','UPI-20260007','2026-09-26',1,'Demo payment record',1,'2026-12-01 14:48:39'),(16,'RCP-20260915-0008',24,20,20000.00,'bank_transfer','BANK_TRANSFER-20260008','2026-09-15',1,'Demo payment record',1,'2026-12-01 14:48:39'),(17,'RCP-20260813-0011',27,23,45000.00,'bank_transfer','BANK_TRANSFER-20260011','2026-08-13',1,'Demo payment record',1,'2026-12-01 14:48:39'),(18,'RCP-20260802-0012',28,24,42000.00,'cash',NULL,'2026-08-02',1,'Demo payment record',1,'2026-12-01 14:48:39');
/*!40000 ALTER TABLE `payments` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `results`
--

DROP TABLE IF EXISTS `results`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `results` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` int(10) unsigned NOT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `examination_id` int(10) unsigned NOT NULL,
  `internal_marks` decimal(5,2) NOT NULL DEFAULT 0.00,
  `external_marks` decimal(5,2) NOT NULL DEFAULT 0.00,
  `total_marks` decimal(6,2) NOT NULL DEFAULT 0.00,
  `max_marks` decimal(6,2) NOT NULL DEFAULT 100.00,
  `percentage` decimal(5,2) NOT NULL DEFAULT 0.00,
  `grade` varchar(4) NOT NULL DEFAULT 'F',
  `status` enum('pass','fail') NOT NULL DEFAULT 'fail',
  `published_at` datetime DEFAULT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_result` (`student_id`,`subject_id`,`examination_id`),
  KEY `idx_results_exam` (`examination_id`),
  KEY `idx_results_student` (`student_id`),
  KEY `fk_results_subject` (`subject_id`),
  CONSTRAINT `fk_results_exam` FOREIGN KEY (`examination_id`) REFERENCES `examinations` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_results_student` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_results_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=69 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `results`
--

LOCK TABLES `results` WRITE;
/*!40000 ALTER TABLE `results` DISABLE KEYS */;
INSERT INTO `results` VALUES (35,13,19,3,40.00,47.00,87.00,100.00,87.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:49:31'),(36,13,20,3,41.00,52.00,93.00,100.00,93.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(37,13,21,3,42.00,57.00,99.00,100.00,99.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(38,13,22,3,43.00,16.00,59.00,100.00,59.00,'C','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(39,14,19,3,41.00,50.00,91.00,100.00,91.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(40,14,20,3,42.00,55.00,97.00,100.00,97.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(41,14,21,3,43.00,34.00,77.00,100.00,77.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(42,14,22,3,44.00,39.00,83.00,100.00,83.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(43,15,19,3,42.00,53.00,95.00,100.00,95.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(44,15,20,3,43.00,58.00,101.00,100.00,101.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(45,15,21,3,44.00,37.00,81.00,100.00,81.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(46,15,22,3,36.00,42.00,78.00,100.00,78.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(47,16,19,3,43.00,56.00,99.00,100.00,99.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(48,16,20,3,44.00,35.00,79.00,100.00,79.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(49,16,21,3,36.00,40.00,76.00,100.00,76.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(50,16,22,3,37.00,45.00,82.00,100.00,82.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(51,17,19,3,44.00,59.00,103.00,100.00,103.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(52,17,20,3,36.00,38.00,74.00,100.00,74.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(53,17,21,3,37.00,43.00,80.00,100.00,80.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(54,17,22,3,38.00,48.00,86.00,100.00,86.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(55,18,19,3,36.00,36.00,72.00,100.00,72.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(56,18,20,3,37.00,41.00,78.00,100.00,78.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(57,18,21,3,38.00,46.00,84.00,100.00,84.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(58,18,22,3,39.00,51.00,90.00,100.00,90.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(59,19,19,3,37.00,39.00,76.00,100.00,76.00,'B+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(60,19,20,3,38.00,44.00,82.00,100.00,82.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(61,19,21,3,39.00,49.00,88.00,100.00,88.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(62,19,22,3,40.00,54.00,94.00,100.00,94.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(63,20,19,3,38.00,42.00,80.00,100.00,80.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(64,20,20,3,39.00,47.00,86.00,100.00,86.00,'A','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(65,20,21,3,40.00,52.00,92.00,100.00,92.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(66,20,22,3,41.00,57.00,98.00,100.00,98.00,'A+','pass','2026-11-11 14:48:39',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `results` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `students`
--

DROP TABLE IF EXISTS `students`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `students` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` varchar(20) NOT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `first_name` varchar(80) NOT NULL,
  `last_name` varchar(80) NOT NULL,
  `email` varchar(120) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `gender` enum('male','female','other') DEFAULT NULL,
  `date_of_birth` date DEFAULT NULL,
  `address` text DEFAULT NULL,
  `admission_date` date NOT NULL,
  `admission_type` enum('regular','transfer','management') NOT NULL DEFAULT 'regular',
  `department_id` int(10) unsigned NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL DEFAULT 1,
  `academic_year` varchar(20) NOT NULL,
  `guardian_name` varchar(120) DEFAULT NULL,
  `guardian_phone` varchar(20) DEFAULT NULL,
  `photo_path` varchar(255) DEFAULT NULL,
  `status` enum('active','inactive','graduated') NOT NULL DEFAULT 'active',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_student_id` (`student_id`),
  UNIQUE KEY `uq_students_email` (`email`),
  KEY `idx_students_department` (`department_id`),
  KEY `idx_students_course` (`course_id`),
  KEY `idx_students_semester` (`semester`),
  KEY `idx_students_name` (`last_name`,`first_name`),
  KEY `fk_students_user` (`user_id`),
  CONSTRAINT `fk_students_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_students_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_students_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `students`
--

LOCK TABLES `students` WRITE;
/*!40000 ALTER TABLE `students` DISABLE KEYS */;
INSERT INTO `students` VALUES (13,'STU-2026-0001',28,'Aditi','Verma','student1@northbridge.edu.in','+91 99120 40001','female','2005-03-05','17, College Road, Ghaziabad, Uttar Pradesh','2026-07-11','regular',14,7,1,'2026-27','Guardian of Aditi','+91 98340 50001',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(14,'STU-2026-0002',29,'Rohan','Kumar','student2@northbridge.edu.in','+91 99120 40002','male','2006-04-06','34, College Road, Ghaziabad, Uttar Pradesh','2026-07-18','regular',14,7,1,'2026-27','Guardian of Rohan','+91 98340 50002',NULL,'active',1,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(15,'STU-2026-0003',30,'Sneha','Patil','student3@northbridge.edu.in','+91 99120 40003','female','2004-05-07','51, College Road, Ghaziabad, Uttar Pradesh','2026-07-25','regular',14,7,1,'2026-27','Guardian of Sneha','+91 98340 50003',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(16,'STU-2026-0004',31,'Karan','Mehta','student4@northbridge.edu.in','+91 99120 40004','male','2005-06-08','68, College Road, Ghaziabad, Uttar Pradesh','2026-08-01','regular',14,7,1,'2026-27','Guardian of Karan','+91 98340 50004',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(17,'STU-2026-0005',32,'Pooja','Sharma','student5@northbridge.edu.in','+91 99120 40005','female','2006-07-09','85, College Road, Ghaziabad, Uttar Pradesh','2026-08-08','regular',14,7,1,'2026-27','Guardian of Pooja','+91 98340 50005',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(18,'STU-2026-0006',33,'Arnav','Gupta','student6@northbridge.edu.in','+91 99120 40006','male','2004-08-10','102, College Road, Ghaziabad, Uttar Pradesh','2026-08-15','management',14,7,1,'2026-27','Guardian of Arnav','+91 98340 50006',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(19,'STU-2026-0007',34,'Ishita','Rao','student7@northbridge.edu.in','+91 99120 40007','female','2005-09-11','119, College Road, Ghaziabad, Uttar Pradesh','2026-08-22','regular',14,7,1,'2026-27','Guardian of Ishita','+91 98340 50007',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(20,'STU-2026-0008',35,'Dev','Malhotra','student8@northbridge.edu.in','+91 99120 40008','male','2006-10-12','136, College Road, Ghaziabad, Uttar Pradesh','2026-08-29','regular',14,7,1,'2026-27','Guardian of Dev','+91 98340 50008',NULL,'active',1,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(21,'STU-2026-0009',36,'Neha','Singh','student9@northbridge.edu.in','+91 99120 40009','female','2004-11-13','153, College Road, Ghaziabad, Uttar Pradesh','2026-09-05','regular',14,7,3,'2026-27','Guardian of Neha','+91 98340 50009',NULL,'active',1,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(22,'STU-2026-0010',37,'Yash','Agarwal','student10@northbridge.edu.in','+91 99120 40010','male','2005-12-14','170, College Road, Ghaziabad, Uttar Pradesh','2026-09-12','regular',14,7,3,'2026-27','Guardian of Yash','+91 98340 50010',NULL,'active',1,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(23,'STU-2026-0011',38,'Meera','Nair','student11@northbridge.edu.in','+91 99120 40011','female','2006-02-15','187, College Road, Ghaziabad, Uttar Pradesh','2026-09-19','regular',15,9,1,'2026-27','Guardian of Meera','+91 98340 50011',NULL,'active',1,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(24,'STU-2026-0012',39,'Tara','Kapoor','student12@northbridge.edu.in','+91 99120 40012','female','2004-03-16','204, College Road, Ghaziabad, Uttar Pradesh','2026-09-26','regular',17,11,1,'2026-27','Guardian of Tara','+91 98340 50012',NULL,'active',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `students` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `subjects`
--

DROP TABLE IF EXISTS `subjects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `subjects` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `name` varchar(120) NOT NULL,
  `course_id` int(10) unsigned NOT NULL,
  `department_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `credits` tinyint(3) unsigned NOT NULL DEFAULT 3,
  `subject_type` enum('theory','practical','elective') NOT NULL DEFAULT 'theory',
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_subjects_code` (`code`),
  KEY `idx_subjects_course_sem` (`course_id`,`semester`),
  KEY `idx_subjects_department` (`department_id`),
  CONSTRAINT `fk_subjects_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_subjects_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `subjects`
--

LOCK TABLES `subjects` WRITE;
/*!40000 ALTER TABLE `subjects` DISABLE KEYS */;
INSERT INTO `subjects` VALUES (19,'BCA101','Programming in C',7,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(20,'BCA102','Data Structures',7,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(21,'BCA103','Database Management Systems',7,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(22,'BCA104','Digital Logic Design',7,14,1,2,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(23,'BCA201','Object Oriented Programming',7,14,2,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(24,'BCA202','Operating Systems',7,14,2,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(25,'BCA203','Computer Networks',7,14,2,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(26,'BCA204','Web Technologies',7,14,2,2,'practical',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(27,'BCA301','Software Engineering',7,14,3,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(28,'BCA302','Data Mining',7,14,3,3,'elective',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(29,'BCS101','Engineering Mathematics',8,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(30,'BCS102','Programming in Python',8,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(31,'BECE101','Circuit Theory',9,15,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(32,'BECE102','Electronic Devices',9,15,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(33,'BBAA101','Principles of Management',11,17,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(34,'BBAA102','Financial Accounting',11,17,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(35,'BME101','Engineering Drawing',10,16,1,2,'practical',1,'2026-12-01 14:48:35','2026-12-01 14:48:35'),(36,'MCA101','Advanced Java',12,14,1,3,'theory',1,'2026-12-01 14:48:35','2026-12-01 14:48:35');
/*!40000 ALTER TABLE `subjects` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `system_settings`
--

DROP TABLE IF EXISTS `system_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `system_settings` (
  `setting_key` varchar(80) NOT NULL,
  `setting_value` text DEFAULT NULL,
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`setting_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_settings`
--

LOCK TABLES `system_settings` WRITE;
/*!40000 ALTER TABLE `system_settings` DISABLE KEYS */;
INSERT INTO `system_settings` VALUES ('academic_year','2026-27','2026-12-01 14:38:35'),('college_address','University Campus, Sector 12, NH-24, Ghaziabad, Uttar Pradesh 201009','2026-12-01 14:38:35'),('college_email','office@northbridge.edu.in','2026-12-01 14:38:35'),('college_name','Northbridge Institute of Technology','2026-12-01 14:38:35'),('college_phone','+91 120 456 7800','2026-12-01 14:38:35'),('college_short_name','NIT College','2026-12-01 14:38:35'),('currency','INR','2026-12-01 14:38:35'),('current_semester','Odd','2026-12-01 14:38:35'),('demo_data_loaded','1','2026-12-01 14:48:39'),('session_start','2026-07-01','2026-12-01 14:38:35');
/*!40000 ALTER TABLE `system_settings` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `timetables`
--

DROP TABLE IF EXISTS `timetables`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `timetables` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_id` int(10) unsigned NOT NULL,
  `department_id` int(10) unsigned NOT NULL,
  `semester` tinyint(3) unsigned NOT NULL,
  `academic_year` varchar(20) NOT NULL,
  `day_of_week` enum('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
  `period` tinyint(3) unsigned NOT NULL,
  `start_time` time NOT NULL,
  `end_time` time NOT NULL,
  `subject_id` int(10) unsigned NOT NULL,
  `faculty_id` int(10) unsigned NOT NULL,
  `classroom` varchar(40) NOT NULL,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_class_slot` (`course_id`,`semester`,`academic_year`,`day_of_week`,`period`),
  KEY `idx_tt_faculty` (`faculty_id`,`day_of_week`,`period`),
  KEY `idx_tt_room` (`classroom`,`day_of_week`,`period`),
  KEY `fk_tt_department` (`department_id`),
  KEY `fk_tt_subject` (`subject_id`),
  CONSTRAINT `fk_tt_course` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_tt_department` FOREIGN KEY (`department_id`) REFERENCES `departments` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_tt_faculty` FOREIGN KEY (`faculty_id`) REFERENCES `faculty` (`id`) ON UPDATE CASCADE,
  CONSTRAINT `fk_tt_subject` FOREIGN KEY (`subject_id`) REFERENCES `subjects` (`id`) ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=79 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `timetables`
--

LOCK TABLES `timetables` WRITE;
/*!40000 ALTER TABLE `timetables` DISABLE KEYS */;
INSERT INTO `timetables` VALUES (41,7,14,1,'2026-27','Monday',1,'09:00:00','09:50:00',20,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(42,7,14,1,'2026-27','Monday',2,'09:50:00','10:40:00',21,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(43,7,14,1,'2026-27','Monday',3,'10:50:00','11:40:00',22,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(44,7,14,1,'2026-27','Monday',4,'11:40:00','12:30:00',19,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(45,7,14,1,'2026-27','Monday',5,'13:30:00','14:20:00',20,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(46,7,14,1,'2026-27','Monday',6,'14:20:00','15:10:00',21,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(47,7,14,1,'2026-27','Tuesday',1,'09:00:00','09:50:00',21,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(48,7,14,1,'2026-27','Tuesday',2,'09:50:00','10:40:00',22,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(49,7,14,1,'2026-27','Tuesday',3,'10:50:00','11:40:00',19,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(50,7,14,1,'2026-27','Tuesday',4,'11:40:00','12:30:00',20,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(51,7,14,1,'2026-27','Tuesday',5,'13:30:00','14:20:00',21,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(52,7,14,1,'2026-27','Tuesday',6,'14:20:00','15:10:00',22,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(53,7,14,1,'2026-27','Wednesday',1,'09:00:00','09:50:00',22,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(54,7,14,1,'2026-27','Wednesday',2,'09:50:00','10:40:00',19,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(55,7,14,1,'2026-27','Wednesday',3,'10:50:00','11:40:00',20,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(56,7,14,1,'2026-27','Wednesday',4,'11:40:00','12:30:00',21,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(57,7,14,1,'2026-27','Wednesday',5,'13:30:00','14:20:00',22,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(58,7,14,1,'2026-27','Wednesday',6,'14:20:00','15:10:00',19,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(59,7,14,1,'2026-27','Thursday',1,'09:00:00','09:50:00',19,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(60,7,14,1,'2026-27','Thursday',2,'09:50:00','10:40:00',20,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(61,7,14,1,'2026-27','Thursday',3,'10:50:00','11:40:00',21,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(62,7,14,1,'2026-27','Thursday',4,'11:40:00','12:30:00',22,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(63,7,14,1,'2026-27','Thursday',5,'13:30:00','14:20:00',19,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(64,7,14,1,'2026-27','Thursday',6,'14:20:00','15:10:00',20,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(65,7,14,1,'2026-27','Friday',1,'09:00:00','09:50:00',20,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(66,7,14,1,'2026-27','Friday',2,'09:50:00','10:40:00',21,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(67,7,14,1,'2026-27','Friday',3,'10:50:00','11:40:00',22,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(68,7,14,1,'2026-27','Friday',4,'11:40:00','12:30:00',19,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(69,7,14,1,'2026-27','Friday',5,'13:30:00','14:20:00',20,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(70,7,14,1,'2026-27','Friday',6,'14:20:00','15:10:00',21,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(71,7,14,1,'2026-27','Saturday',1,'09:00:00','09:50:00',21,6,'CSE-101',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(72,7,14,1,'2026-27','Saturday',2,'09:50:00','10:40:00',22,7,'CSE-102',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(73,7,14,1,'2026-27','Saturday',3,'10:50:00','11:40:00',19,6,'CSE-103',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(74,7,14,1,'2026-27','Saturday',4,'11:40:00','12:30:00',20,7,'CSE-104',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(75,7,14,1,'2026-27','Saturday',5,'13:30:00','14:20:00',21,6,'CSE-105',1,'2026-12-01 14:48:39','2026-12-01 14:48:39'),(76,7,14,1,'2026-27','Saturday',6,'14:20:00','15:10:00',22,7,'CSE-106',1,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `timetables` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `username` varchar(60) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('admin','faculty','student') NOT NULL,
  `full_name` varchar(120) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `status` enum('active','inactive') NOT NULL DEFAULT 'active',
  `must_change_password` tinyint(1) NOT NULL DEFAULT 0,
  `is_demo` tinyint(1) NOT NULL DEFAULT 0,
  `last_login` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_users_username` (`username`),
  UNIQUE KEY `uq_users_email` (`email`),
  KEY `idx_users_role` (`role`),
  KEY `idx_users_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=42 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'admin','admin@northbridge.edu.in','scrypt:32768:8:1$Q1s32GVVTq8wUEzQ$aaa94a45b2fb6f693229ea950065c875eca09b23b80b3e26316d542a91a56ca077c75998802171026c5585807b8f95f6c0d3ab2ded8382d8366b38d93c7ec72b','admin','Aarav Sharma','+91 120 456 7800','active',0,0,'2026-12-01 15:02:32','2026-12-01 14:39:21','2026-12-01 15:02:32'),(23,'faculty1','faculty1@northbridge.edu.in','scrypt:32768:8:1$yDoWLU7DTybzAHYy$faba67325aa42ece4a90d98a99d4f90f415d82dbdbbfe8f9772bfaf2eca29430e2c0d8ce3d778711ed30a98229ae0498a41e3884d18a89dfca31e161395d9c44','faculty','Riya Desai','+91 98765 40001','active',0,1,'2026-12-01 15:10:03','2026-12-01 14:48:35','2026-12-01 15:10:03'),(24,'faculty2','faculty2@northbridge.edu.in','scrypt:32768:8:1$kbkBkttNOFNFxVd4$569576e93006f5d5c5f0187c337899a1bf73d3efe5c032c544cb34a1c7bdd10792fde6b7906fe4b9b0789e596dcc1c559ce08218ee5f0c9df8c347aca784b9fb','faculty','Arjun Nair','+91 98765 40002','active',0,1,NULL,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(25,'faculty3','faculty3@northbridge.edu.in','scrypt:32768:8:1$O3Qiy4009xICo40d$63a283a6ff1f0f7edd22292e252c8f27c6c13cb71f96473e4908165b90be2802a3f4e638206a782241ec7984a7298170b5d2ffd27577485aa6379038731aee74','faculty','Sanjay Rao','+91 98765 40003','active',0,1,NULL,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(26,'faculty4','faculty4@northbridge.edu.in','scrypt:32768:8:1$4XM5VnSsKPTfJD9k$8d730ca51b7bd7e2dc4158c73f07872d0666c53649cd62685a658c1be64b4bd9c1c2cc755cc0c7af4604dfc26ba531d803a42fb2fd1184cf1800ab8be881f75a','faculty','Kavita Joshi','+91 98765 40004','active',0,1,NULL,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(27,'faculty5','faculty5@northbridge.edu.in','scrypt:32768:8:1$9N7X05cZSSKirFoo$d5c363481c2d4e0cbf331b577b300037181e813de971dc24625bb20beff4bc0728b85b3ad0ef1a1c602ec8b9f33bd04f50e2f24650120fde3f6ee029cbec8c75','faculty','Vikram Singh','+91 98765 40005','active',0,1,NULL,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(28,'student1','student1@northbridge.edu.in','scrypt:32768:8:1$DFa0zy1u0phHoqLf$9d8771fdf1b2437f9fe42315187c25e03cb38858d4b4799c4ed5ea0ec05dd69378b8c181d3eefe0f091cfb08419e8ebeada5ff34997959a56c173670e6de8d70','student','Aditi Verma','+91 99120 40001','active',0,1,'2026-12-01 15:08:15','2026-12-01 14:48:36','2026-12-01 15:08:15'),(29,'student2','student2@northbridge.edu.in','scrypt:32768:8:1$XAoCHGoncrEqbKuU$d36c2e6708796c25f9cb2e6220f6dcb3368252550f47c2cdd0ac8248324a368b481a92b3b830902247216a802943df5bea8742bdd123e32ea33fd38b3f07af70','student','Rohan Kumar','+91 99120 40002','active',0,1,NULL,'2026-12-01 14:48:36','2026-12-01 14:48:36'),(30,'student3','student3@northbridge.edu.in','scrypt:32768:8:1$UlvJEPnTxLq6wEEc$c15934ed64b6bce2ccb6aaa83ec7f19d1810fc542a3a9d39ca8c7eab54d6fd08ee645d5a5e5ffa6898c659bac5be2ce7df4cc5ed6eb732ed344c108d3f7ae31b','student','Sneha Patil','+91 99120 40003','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(31,'student4','student4@northbridge.edu.in','scrypt:32768:8:1$l0znrsOufNnaH70i$c36ede5a35d97f9895915bdeba6b34d2b031f064e05d60a65db30e418b1c3ac1c25de2cb2ae87ff3dcd8b2c9742ee15c8f98ceaba862b2cce1d0608f94172b3a','student','Karan Mehta','+91 99120 40004','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(32,'student5','student5@northbridge.edu.in','scrypt:32768:8:1$yixhZ0bcxzsjZZMs$887e01ffd8de8258b8dba8c8da33ca7f22606d565546db4d6b65cf8603f9d17266ce4db3cd7aa68f7c53c055cf366f585d1d52891348402df2df32d0863bf4e3','student','Pooja Sharma','+91 99120 40005','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(33,'student6','student6@northbridge.edu.in','scrypt:32768:8:1$WjBS2ftVVSH7bXiz$14544c18ea65a2416c5727ff5728d86d57c843540de19336fdfdf4c5efd527669f4fe46b6fb1872a6aa5f990e2876368ab0e2607d079acc090b23271eeb7d4d0','student','Arnav Gupta','+91 99120 40006','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(34,'student7','student7@northbridge.edu.in','scrypt:32768:8:1$mbqLTZziZEKw9eVk$20c2bc852f2885f0c370fde09cfa1a57501a93beb6f3177d9d2e4c289e956a1b33f301f36c0a6ebb7068c691d4c10dd3321c4ad26a6d4b29bfa2a11f924414f2','student','Ishita Rao','+91 99120 40007','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(35,'student8','student8@northbridge.edu.in','scrypt:32768:8:1$L7OtsfKIqYxJ1Zm1$4d3cfd39f50980f43c172888913eb654059c05a9f27583d67cdcac5d3fee733e28ec133ae217d3b0879edfb6999a1722e985a3175634c59facf40308f701f5f5','student','Dev Malhotra','+91 99120 40008','active',0,1,NULL,'2026-12-01 14:48:37','2026-12-01 14:48:37'),(36,'student9','student9@northbridge.edu.in','scrypt:32768:8:1$ypZj65XjkWuVTfV1$d8be426cdce54ef80c48a35c4c43f9c9647c01e1065ea5760b07785097b5535348a095cdd08c4327b4cc155c601e85aae4f0ed160f780413fe3b16157eecb7f2','student','Neha Singh','+91 99120 40009','active',0,1,NULL,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(37,'student10','student10@northbridge.edu.in','scrypt:32768:8:1$iRhd1daq54OBWmb5$a4f543321245806e9c5b40795a3a9ba7a8a6aa9c98c41ec240348f1efeda7a28a974c725fcbade35c7512a813874546ee961e2af450d4c1558ec43e0da6532f8','student','Yash Agarwal','+91 99120 40010','active',0,1,NULL,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(38,'student11','student11@northbridge.edu.in','scrypt:32768:8:1$rO4iRBWEqO1mJTyX$47cae44b6a2c2926f1d115ea3006cd2b1eb597adb79957d1ea037480fbff807624e7349496711c7bff7890483571e777327389834f219b5dc1a4473909f96ffb','student','Meera Nair','+91 99120 40011','active',0,1,NULL,'2026-12-01 14:48:38','2026-12-01 14:48:38'),(39,'student12','student12@northbridge.edu.in','scrypt:32768:8:1$TYgFpku7mSGEZ95z$3075b980f934c9c7ccce6b0930a02192dee8ca1f391c98d3d2b7401e24d8f981b274df05eb0004a631112b541e744d52e6ee1218e403a4952bf8d55a607a16ca','student','Tara Kapoor','+91 99120 40012','active',0,1,NULL,'2026-12-01 14:48:39','2026-12-01 14:48:39');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping routines for database 'college_erp'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-01 15:20:38
