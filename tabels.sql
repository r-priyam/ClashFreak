--
-- PostgreSQL database dump
--

-- Dumped from database version 12.6 (Ubuntu 12.6-0ubuntu0.20.04.1)
-- Dumped by pg_dump version 12.6 (Ubuntu 12.6-0ubuntu0.20.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: blacklisted_guilds; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.blacklisted_guilds (
    guild_id bigint,
    guild_name character varying(50),
    reason character varying(50)
);


ALTER TABLE public.blacklisted_guilds OWNER TO postgres;

--
-- Name: blacklisted_users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.blacklisted_users (
    user_id bigint,
    user_name character varying(50),
    reason character varying(50)
);


ALTER TABLE public.blacklisted_users OWNER TO postgres;

--
-- Name: clan_activity_tracker; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_activity_tracker (
    clan_tag text,
    player_tag text,
    recorded_at timestamp without time zone
);


ALTER TABLE public.clan_activity_tracker OWNER TO postgres;

--
-- Name: clan_cg_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_cg_board (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL
);


ALTER TABLE public.clan_cg_board OWNER TO postgres;

--
-- Name: clan_donation_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_donation_board (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    message_id_2 bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL
);


ALTER TABLE public.clan_donation_board OWNER TO postgres;

--
-- Name: clan_donation_logs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_donation_logs (
    guild_id bigint,
    channel_id bigint,
    toggle boolean,
    type text,
    clan_tag text NOT NULL,
    clan_name text,
    detailed text,
    "interval" interval DEFAULT ((0 || ' minutes'::text))::interval
);


ALTER TABLE public.clan_donation_logs OWNER TO postgres;

--
-- Name: clan_games_points; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_games_points (
    player_name character varying(20),
    player_tag character varying(16) NOT NULL,
    cg_point bigint,
    month character varying(12),
    new_points bigint DEFAULT 0 NOT NULL,
    clan_name character varying(20),
    clan_tag character varying(20),
    last_updated timestamp without time zone
);


ALTER TABLE public.clan_games_points OWNER TO postgres;

--
-- Name: clan_last_online_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_last_online_board (
    guild_name character varying(50),
    guild_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    sunday bigint DEFAULT 0 NOT NULL,
    monday bigint DEFAULT 0 NOT NULL,
    tuesday bigint DEFAULT 0 NOT NULL,
    wednesday bigint DEFAULT 0 NOT NULL,
    thursday bigint DEFAULT 0 NOT NULL,
    friday bigint DEFAULT 0 NOT NULL,
    saturday bigint DEFAULT 0 NOT NULL
);


ALTER TABLE public.clan_last_online_board OWNER TO postgres;

--
-- Name: clan_member_log; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_member_log (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    toggle boolean
);


ALTER TABLE public.clan_member_log OWNER TO postgres;

--
-- Name: clan_trophies_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_trophies_board (
    guild_name character varying(50),
    guild_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint
);


ALTER TABLE public.clan_trophies_board OWNER TO postgres;

--
-- Name: clan_ver_conf; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_ver_conf (
    guild_name character varying(50),
    guild_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    state boolean
);


ALTER TABLE public.clan_ver_conf OWNER TO postgres;

--
-- Name: clan_war_feed; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_war_feed (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    update boolean,
    cwl boolean,
    message_1 bigint,
    message_2 bigint,
    message_3 bigint,
    message_4 bigint,
    message_5 bigint,
    message_6 bigint,
    message_7 bigint,
    missed_message boolean
);


ALTER TABLE public.clan_war_feed OWNER TO postgres;

--
-- Name: clanmessage; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clanmessage (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    requirements character varying(100),
    toggle boolean
);


ALTER TABLE public.clanmessage OWNER TO postgres;

--
-- Name: clans; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clans (
    guild_id bigint,
    user_id bigint,
    tag character varying(15),
    clan_name character varying(18)
);


ALTER TABLE public.clans OWNER TO postgres;

--
-- Name: disabled_channels; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.disabled_channels (
    guild_id bigint,
    user_id bigint,
    channel_id bigint NOT NULL
);


ALTER TABLE public.disabled_channels OWNER TO postgres;

--
-- Name: guilds_prefix; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.guilds_prefix (
    guild_id bigint NOT NULL,
    guild_prefix character varying(10)
);


ALTER TABLE public.guilds_prefix OWNER TO postgres;

--
-- Name: last_online_data; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.last_online_data (
    clan_name character varying(20),
    clan_tag character varying(20),
    player_name character varying(20),
    player_tag character varying(16) NOT NULL,
    last_updated timestamp without time zone,
    donations bigint DEFAULT 0 NOT NULL
);


ALTER TABLE public.last_online_data OWNER TO postgres;

--
-- Name: players; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.players (
    guild_id bigint,
    user_id bigint,
    tag character varying(15) NOT NULL,
    player_name character varying(18)
);


ALTER TABLE public.players OWNER TO postgres;

--
-- Name: players_test; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.players_test (
    player_tag text,
    fake_clan_tag text
);


ALTER TABLE public.players_test OWNER TO postgres;

--
-- Name: test; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.test (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20)
);


ALTER TABLE public.test OWNER TO postgres;

--
-- Name: clan_cg_board clan_cg_board_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_cg_board
    ADD CONSTRAINT clan_cg_board_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_donation_logs clan_donation_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_donation_logs
    ADD CONSTRAINT clan_donation_logs_pkey PRIMARY KEY (clan_tag);


--
-- Name: clan_donation_board clan_fonation_board_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_donation_board
    ADD CONSTRAINT clan_fonation_board_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_games_points clan_games_points_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_games_points
    ADD CONSTRAINT clan_games_points_pkey PRIMARY KEY (player_tag);


--
-- Name: clan_last_online_board clan_last_online_board_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_last_online_board
    ADD CONSTRAINT clan_last_online_board_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_member_log clan_member_log_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_member_log
    ADD CONSTRAINT clan_member_log_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_trophies_board clan_trophies_board_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_trophies_board
    ADD CONSTRAINT clan_trophies_board_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_ver_conf clan_ver_conf_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_ver_conf
    ADD CONSTRAINT clan_ver_conf_pk PRIMARY KEY (clan_tag);


--
-- Name: clan_war_feed clan_war_feed_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_war_feed
    ADD CONSTRAINT clan_war_feed_pk PRIMARY KEY (clan_tag);


--
-- Name: clanmessage clanmessage_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clanmessage
    ADD CONSTRAINT clanmessage_pk PRIMARY KEY (clan_tag);


--
-- Name: disabled_channels disabled_channels_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.disabled_channels
    ADD CONSTRAINT disabled_channels_pkey PRIMARY KEY (channel_id);


--
-- Name: guilds_prefix guilds_prefix_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.guilds_prefix
    ADD CONSTRAINT guilds_prefix_pkey PRIMARY KEY (guild_id);


--
-- Name: last_online_data last_online_data_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.last_online_data
    ADD CONSTRAINT last_online_data_pkey PRIMARY KEY (player_tag);


--
-- Name: players players_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT players_pkey PRIMARY KEY (tag);


--
-- PostgreSQL database dump complete
--