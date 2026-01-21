-- phpMyAdmin SQL Dump
-- version 5.1.2
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Jan 19, 2026 at 01:21 PM
-- Server version: 8.0.42
-- PHP Version: 8.0.1

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `assistant_1c_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `app_chat`
--

CREATE TABLE `app_chat` (
  `id` bigint NOT NULL,
  `title` varchar(255) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` bigint NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `app_chat`
--

INSERT INTO `app_chat` (`id`, `title`, `created_at`, `updated_at`, `user_id`) VALUES
(5, 'Привет', '2026-01-19 13:09:41.522168', '2026-01-19 13:09:50.121055', 1);

-- --------------------------------------------------------

--
-- Table structure for table `app_chatmessage`
--

CREATE TABLE `app_chatmessage` (
  `id` bigint NOT NULL,
  `role` varchar(10) NOT NULL,
  `content` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `chat_id` bigint NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `app_chatmessage`
--

INSERT INTO `app_chatmessage` (`id`, `role`, `content`, `created_at`, `chat_id`) VALUES
(7, 'user', 'Привет', '2026-01-19 13:09:41.526341', 5),
(8, 'bot', '### Итоговый обзор рассмотренных документов\n\n#### 1. **Учет доходов будущих периодов**\n\nРассматривалась методика учета доходов будущих периодов в «1С:Бухгалтерия государственного учреждения, ред. 2.0». Приведен практический пример учета арендных платежей с использованием графиков платежей и реализации. Рассмотрены этапы настройки и ведения учета доходов будущих периодов, а также способы корректировки доходов при изменении условий договора аренды.\n\n---\n\n#### 2. **Расширенные настройки отчетов**\n\nПодробно описаны инструменты и шаги по настройке расширенных отчетов в различных конфигурациях 1С, таких как «1С:Документооборот государственного учреждения», «1С:Бухгалтерия государственного учреждения» и «1С:Зарплата и кадры государственного учреждения». Рассмотрены такие аспекты, как настройка полей, использование отборов и создание вычисляемых полей.\n\n---\n\n#### 3. **Подключение и изменение настроек сервиса «1С-Отчетность»**\n\nПредставлены пошаговые инструкции по подключению и изменению настроек сервиса «1С-Отчетность» в программах «1С:Бухгалтерия государственного учреждения, ред. 2» и «1С:Зарплата и кадры государственного учреждения, ред. 3». Описаны требования к настройке и процессу подачи заявлений на подключение и изменение настроек.\n\n---\n\n#### 4. **Планировки помещений и площадей**\n\nРассматривается процесс работы с файлами планировок в конфигурации «Аренда и управление недвижимостью» для «1С:Бухгалтерия государственного учреждения». Описаны этапы создания, разметки и переноса информации из файла планировки в систему, а также интеграция планировок с объектами недвижимости.\n\n---\n\n#### 5. **Изменения во внутреннем электронном документообороте (ВЭДО)**\n\nРассмотрены изменения, вступившие в силу с 2024 года, касающиеся порядка ведения внутреннего электронного документооборота (ВЭДО) государственными учреждениями. Описаны изменения в стандарте «Учетная политика, оценочные значения и ошибки», а также приведена информация о методических рекомендациях Минфина РФ.\n\n---\n\n#### 6. **Перечисления на карты МИР**\n\nРассмотрен механизм обмена данными о перечислениях на карты МИР между программами «1С:Зарплата и кадры государственного учреждения, ред. 3» и «1С:Бухгалтерия государственного учреждения, ред. 2». Подробно описаны настройки синхронизации данных и правила заполнения документов для перечислений.\n\n---\n\n#### 7. **Конфигурация «Аренда и управление недвижимостью»**\n\nДетально разобрана функциональность конфигурации «Аренда и управление недвижимостью» для «1С:Бухгалтерия государственного учреждения». Описаны блоки управления объектами недвижимости, договорами аренды, взаиморасчетами, эксплуатацией и отчетами, а также приведены практические примеры работы с системой.\n\n---\n\nЭти документы охватывают широкий спектр задач, возникающих при работе с государственными учреждениями, и предлагают эффективные подходы к решению повседневных задач.', '2026-01-19 13:09:50.113464', 5);

-- --------------------------------------------------------

--
-- Table structure for table `app_documentfile`
--

CREATE TABLE `app_documentfile` (
  `id` bigint NOT NULL,
  `file_id` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `description` longtext,
  `file_content` longtext,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `uploaded_by_id` bigint DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

-- --------------------------------------------------------

--
-- Table structure for table `app_feedback`
--

CREATE TABLE `app_feedback` (
  `id` bigint NOT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(254) NOT NULL,
  `subject` varchar(200) NOT NULL,
  `message` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `is_read` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `app_feedback`
--

INSERT INTO `app_feedback` (`id`, `name`, `email`, `subject`, `message`, `created_at`, `is_read`) VALUES
(1, 'Тест', 'test@gmail.com', 'тест', 'тест', '2026-01-18 15:23:24.150992', 1);

-- --------------------------------------------------------

--
-- Table structure for table `app_user`
--

CREATE TABLE `app_user` (
  `id` bigint NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `role` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `app_user`
--

INSERT INTO `app_user` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`, `role`, `created_at`, `updated_at`) VALUES
(1, 'pbkdf2_sha256$1000000$LEOFrhksBrd9SdtSwHbyXT$UpELMkaLY86MzqyfqTD1Jkd0aBTb4J4v7FxyNS8JSqY=', '2026-01-19 12:45:24.878546', 1, 'admin', '', '', 'admin@gmail.com', 1, 1, '2026-01-18 12:53:25.050685', 'user', '2026-01-18 12:53:26.273003', '2026-01-18 12:53:26.273003'),
(2, 'pbkdf2_sha256$1000000$xeJx8hb4NkrCRUAYcedaW8$+2sWd6TF9mm+CS3Us08s9LHpVmDrTehd6UqEp1/FtX4=', '2026-01-19 11:24:03.774798', 0, 'user', 'Юзер', 'Юзеров', 'user@gmail.com', 0, 1, '2026-01-18 15:23:58.890674', 'user', '2026-01-18 15:23:59.632602', '2026-01-18 15:23:59.632602');

-- --------------------------------------------------------

--
-- Table structure for table `app_user_groups`
--

CREATE TABLE `app_user_groups` (
  `id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `group_id` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

-- --------------------------------------------------------

--
-- Table structure for table `app_user_user_permissions`
--

CREATE TABLE `app_user_user_permissions` (
  `id` bigint NOT NULL,
  `user_id` bigint NOT NULL,
  `permission_id` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

-- --------------------------------------------------------

--
-- Table structure for table `auth_group`
--

CREATE TABLE `auth_group` (
  `id` int NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

-- --------------------------------------------------------

--
-- Table structure for table `auth_group_permissions`
--

CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

-- --------------------------------------------------------

--
-- Table structure for table `auth_permission`
--

CREATE TABLE `auth_permission` (
  `id` int NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add log entry', 1, 'add_logentry'),
(2, 'Can change log entry', 1, 'change_logentry'),
(3, 'Can delete log entry', 1, 'delete_logentry'),
(4, 'Can view log entry', 1, 'view_logentry'),
(5, 'Can add permission', 2, 'add_permission'),
(6, 'Can change permission', 2, 'change_permission'),
(7, 'Can delete permission', 2, 'delete_permission'),
(8, 'Can view permission', 2, 'view_permission'),
(9, 'Can add group', 3, 'add_group'),
(10, 'Can change group', 3, 'change_group'),
(11, 'Can delete group', 3, 'delete_group'),
(12, 'Can view group', 3, 'view_group'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add session', 5, 'add_session'),
(18, 'Can change session', 5, 'change_session'),
(19, 'Can delete session', 5, 'delete_session'),
(20, 'Can view session', 5, 'view_session'),
(21, 'Can add Обратная связь', 6, 'add_feedback'),
(22, 'Can change Обратная связь', 6, 'change_feedback'),
(23, 'Can delete Обратная связь', 6, 'delete_feedback'),
(24, 'Can view Обратная связь', 6, 'view_feedback'),
(25, 'Can add Пользователь', 7, 'add_user'),
(26, 'Can change Пользователь', 7, 'change_user'),
(27, 'Can delete Пользователь', 7, 'delete_user'),
(28, 'Can view Пользователь', 7, 'view_user'),
(29, 'Can add Файл документа', 8, 'add_documentfile'),
(30, 'Can change Файл документа', 8, 'change_documentfile'),
(31, 'Can delete Файл документа', 8, 'delete_documentfile'),
(32, 'Can view Файл документа', 8, 'view_documentfile'),
(33, 'Can add Чат', 9, 'add_chat'),
(34, 'Can change Чат', 9, 'change_chat'),
(35, 'Can delete Чат', 9, 'delete_chat'),
(36, 'Can view Чат', 9, 'view_chat'),
(37, 'Can add Сообщение чата', 10, 'add_chatmessage'),
(38, 'Can change Сообщение чата', 10, 'change_chatmessage'),
(39, 'Can delete Сообщение чата', 10, 'delete_chatmessage'),
(40, 'Can view Сообщение чата', 10, 'view_chatmessage');

-- --------------------------------------------------------

--
-- Table structure for table `django_admin_log`
--

CREATE TABLE `django_admin_log` (
  `id` int NOT NULL,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint UNSIGNED NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` bigint NOT NULL
) ;

-- --------------------------------------------------------

--
-- Table structure for table `django_content_type`
--

CREATE TABLE `django_content_type` (
  `id` int NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(1, 'admin', 'logentry'),
(9, 'app', 'chat'),
(10, 'app', 'chatmessage'),
(8, 'app', 'documentfile'),
(6, 'app', 'feedback'),
(7, 'app', 'user'),
(3, 'auth', 'group'),
(2, 'auth', 'permission'),
(4, 'contenttypes', 'contenttype'),
(5, 'sessions', 'session');

-- --------------------------------------------------------

--
-- Table structure for table `django_migrations`
--

CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-01-18 12:41:03.770705'),
(2, 'contenttypes', '0002_remove_content_type_name', '2026-01-18 12:41:03.896625'),
(3, 'auth', '0001_initial', '2026-01-18 12:41:04.239292'),
(4, 'auth', '0002_alter_permission_name_max_length', '2026-01-18 12:41:04.319038'),
(5, 'auth', '0003_alter_user_email_max_length', '2026-01-18 12:41:04.326582'),
(6, 'auth', '0004_alter_user_username_opts', '2026-01-18 12:41:04.333085'),
(7, 'auth', '0005_alter_user_last_login_null', '2026-01-18 12:41:04.339837'),
(8, 'auth', '0006_require_contenttypes_0002', '2026-01-18 12:41:04.342130'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2026-01-18 12:41:04.348727'),
(10, 'auth', '0008_alter_user_username_max_length', '2026-01-18 12:41:04.356761'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2026-01-18 12:41:04.362925'),
(12, 'auth', '0010_alter_group_name_max_length', '2026-01-18 12:41:04.447399'),
(13, 'auth', '0011_update_proxy_permissions', '2026-01-18 12:41:04.453760'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2026-01-18 12:41:04.463215'),
(15, 'app', '0001_initial', '2026-01-18 12:41:05.045157'),
(16, 'admin', '0001_initial', '2026-01-18 12:41:05.249325'),
(17, 'admin', '0002_logentry_remove_auto_add', '2026-01-18 12:41:05.258587'),
(18, 'admin', '0003_logentry_add_action_flag_choices', '2026-01-18 12:41:05.271651'),
(19, 'sessions', '0001_initial', '2026-01-18 12:41:05.325507'),
(20, 'app', '0002_chat_chatmessage', '2026-01-18 15:28:59.283902');

-- --------------------------------------------------------

--
-- Table structure for table `django_session`
--

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

--
-- Dumping data for table `django_session`
--

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES
('9arfgnxgdmnhn2ywuifmygr1jl6u461z', '.eJxVjMsOwiAQRf-FtSG8poBL934DGRiQqoGktCvjv2uTLnR7zzn3xQJuaw3byEuYiZ2ZZKffLWJ65LYDumO7dZ56W5c58l3hBx382ik_L4f7d1Bx1G-tjDTORWE8QKZUCjoQRWggZwELOU-go5-SmtBILQlttiCsjEoXIzJ7fwDTGDd2:1vhodI:68t_2_Lq8V9hPYRlj53pslG2t-3HLIxP3WYoa1aFTwM', '2026-02-02 12:45:24.881803');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `app_chat`
--
ALTER TABLE `app_chat`
  ADD PRIMARY KEY (`id`),
  ADD KEY `app_chat_user_id_3d3dfe05_fk_app_user_id` (`user_id`);

--
-- Indexes for table `app_chatmessage`
--
ALTER TABLE `app_chatmessage`
  ADD PRIMARY KEY (`id`),
  ADD KEY `app_chatmessage_chat_id_d398c475_fk_app_chat_id` (`chat_id`);

--
-- Indexes for table `app_documentfile`
--
ALTER TABLE `app_documentfile`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `file_id` (`file_id`),
  ADD KEY `app_documentfile_uploaded_by_id_efcab7c1_fk_app_user_id` (`uploaded_by_id`);

--
-- Indexes for table `app_feedback`
--
ALTER TABLE `app_feedback`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `app_user`
--
ALTER TABLE `app_user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `app_user_groups`
--
ALTER TABLE `app_user_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `app_user_groups_user_id_group_id_73b8e940_uniq` (`user_id`,`group_id`),
  ADD KEY `app_user_groups_group_id_e774d92c_fk_auth_group_id` (`group_id`);

--
-- Indexes for table `app_user_user_permissions`
--
ALTER TABLE `app_user_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `app_user_user_permissions_user_id_permission_id_7c8316ce_uniq` (`user_id`,`permission_id`),
  ADD KEY `app_user_user_permis_permission_id_4ef8e133_fk_auth_perm` (`permission_id`);

--
-- Indexes for table `auth_group`
--
ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indexes for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

--
-- Indexes for table `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

--
-- Indexes for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  ADD KEY `django_admin_log_user_id_c564eba6_fk_app_user_id` (`user_id`);

--
-- Indexes for table `django_content_type`
--
ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

--
-- Indexes for table `django_migrations`
--
ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `django_session`
--
ALTER TABLE `django_session`
  ADD PRIMARY KEY (`session_key`),
  ADD KEY `django_session_expire_date_a5c62663` (`expire_date`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `app_chat`
--
ALTER TABLE `app_chat`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `app_chatmessage`
--
ALTER TABLE `app_chatmessage`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT for table `app_documentfile`
--
ALTER TABLE `app_documentfile`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `app_feedback`
--
ALTER TABLE `app_feedback`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `app_user`
--
ALTER TABLE `app_user`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `app_user_groups`
--
ALTER TABLE `app_user_groups`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `app_user_user_permissions`
--
ALTER TABLE `app_user_user_permissions`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `auth_group`
--
ALTER TABLE `auth_group`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `auth_permission`
--
ALTER TABLE `auth_permission`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=41;

--
-- AUTO_INCREMENT for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  MODIFY `id` int NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `django_content_type`
--
ALTER TABLE `django_content_type`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `django_migrations`
--
ALTER TABLE `django_migrations`
  MODIFY `id` bigint NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `app_chat`
--
ALTER TABLE `app_chat`
  ADD CONSTRAINT `app_chat_user_id_3d3dfe05_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`);

--
-- Constraints for table `app_chatmessage`
--
ALTER TABLE `app_chatmessage`
  ADD CONSTRAINT `app_chatmessage_chat_id_d398c475_fk_app_chat_id` FOREIGN KEY (`chat_id`) REFERENCES `app_chat` (`id`);

--
-- Constraints for table `app_documentfile`
--
ALTER TABLE `app_documentfile`
  ADD CONSTRAINT `app_documentfile_uploaded_by_id_efcab7c1_fk_app_user_id` FOREIGN KEY (`uploaded_by_id`) REFERENCES `app_user` (`id`);

--
-- Constraints for table `app_user_groups`
--
ALTER TABLE `app_user_groups`
  ADD CONSTRAINT `app_user_groups_group_id_e774d92c_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `app_user_groups_user_id_e6f878f6_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`);

--
-- Constraints for table `app_user_user_permissions`
--
ALTER TABLE `app_user_user_permissions`
  ADD CONSTRAINT `app_user_user_permis_permission_id_4ef8e133_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `app_user_user_permissions_user_id_24780b52_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`);

--
-- Constraints for table `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

--
-- Constraints for table `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

--
-- Constraints for table `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  ADD CONSTRAINT `django_admin_log_user_id_c564eba6_fk_app_user_id` FOREIGN KEY (`user_id`) REFERENCES `app_user` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
