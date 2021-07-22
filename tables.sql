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
-- Name: channel_link; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.channel_link (
    guild_id bigint,
    channel_id bigint NOT NULL,
    clan_tag text
);


ALTER TABLE public.channel_link OWNER TO postgres;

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
    clan_name character varying(20),
    clan_tag character varying(20) NOT NULL,
    type integer DEFAULT 0 NOT NULL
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
-- Name: clan_embed; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_embed (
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


ALTER TABLE public.clan_embed OWNER TO postgres;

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
    guild_id bigint,
    clan_tag character varying(20) NOT NULL,
    channel_id bigint,
    message_id bigint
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
-- Name: clan_super_troops_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_super_troops_board (
    guild_id bigint,
    clan_tag character varying NOT NULL,
    channel_id bigint,
    message_id bigint,
    toggle boolean
);


ALTER TABLE public.clan_super_troops_board OWNER TO postgres;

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
    state boolean,
    label character varying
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
    missed_message boolean,
    opponent_tag text
);


ALTER TABLE public.clan_war_feed OWNER TO postgres;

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
-- Name: commands; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.commands (
    guild_id bigint,
    channel_id bigint,
    author_id bigint,
    used timestamp without time zone,
    prefix text,
    command text,
    failed boolean
);


ALTER TABLE public.commands OWNER TO postgres;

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
-- Name: donation_records; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.donation_records (
    clan_tag text,
    player_tag text NOT NULL,
    donations bigint DEFAULT 0 NOT NULL,
    receives bigint DEFAULT 0 NOT NULL,
    season_id integer
);


ALTER TABLE public.donation_records OWNER TO postgres;

--
-- Name: guilds_config; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.guilds_config (
    guild_id bigint NOT NULL,
    guild_prefix character varying(10),
    profile_managing_role bigint
);


ALTER TABLE public.guilds_config OWNER TO postgres;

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
-- Name: player_flags; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.player_flags (
    player_tag text,
    clan_tag text,
    reason text,
    responsible_author bigint,
    "timestamp" timestamp without time zone
);


ALTER TABLE public.player_flags OWNER TO postgres;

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
-- Name: tournament_registrations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tournament_registrations (
    tournament_id bigint NOT NULL,
    player_tag text NOT NULL,
    registration_time timestamp without time zone,
    user_id bigint
);


ALTER TABLE public.tournament_registrations OWNER TO postgres;

--
-- Name: tournaments; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tournaments (
    id integer NOT NULL,
    clan_tag text,
    tournament_name text,
    start_time timestamp without time zone,
    end_time timestamp without time zone,
    guild_id bigint,
    channel_id bigint,
    author_id bigint,
    requirements text,
    active boolean,
    reporting_channel bigint,
    applications bigint,
    role_id bigint,
    minimum_town_hall integer
);


ALTER TABLE public.tournaments OWNER TO postgres;

--
-- Name: tournaments_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.tournaments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.tournaments_id_seq OWNER TO postgres;

--
-- Name: tournaments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.tournaments_id_seq OWNED BY public.tournaments.id;


--
-- Name: users_config; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users_config (
    user_id bigint NOT NULL,
    time_zone character varying
);


ALTER TABLE public.users_config OWNER TO postgres;

--
-- Name: war_attacks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.war_attacks (
    id integer NOT NULL,
    clan_tag text,
    opponent_tag text,
    prep_start_time timestamp without time zone,
    load_time timestamp without time zone DEFAULT now(),
    player_tag text,
    defender_tag text,
    attack_order integer,
    stars integer,
    destruction numeric
);


ALTER TABLE public.war_attacks OWNER TO postgres;

--
-- Name: war_attacks_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.war_attacks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.war_attacks_id_seq OWNER TO postgres;

--
-- Name: war_attacks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.war_attacks_id_seq OWNED BY public.war_attacks.id;


--
-- Name: war_missed_attacks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.war_missed_attacks (
    id integer NOT NULL,
    clan_tag text,
    opponent_tag text,
    prep_start_time timestamp without time zone,
    load_time timestamp without time zone DEFAULT now(),
    player_tag text,
    attacks_missed integer
);


ALTER TABLE public.war_missed_attacks OWNER TO postgres;

--
-- Name: war_missed_attacks_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.war_missed_attacks_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.war_missed_attacks_id_seq OWNER TO postgres;

--
-- Name: war_missed_attacks_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.war_missed_attacks_id_seq OWNED BY public.war_missed_attacks.id;


--
-- Name: war_records; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.war_records (
    id integer NOT NULL,
    clan_tag character varying(17),
    opponent_tag character varying(17),
    end_time timestamp without time zone
);


ALTER TABLE public.war_records OWNER TO postgres;

--
-- Name: war_records_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.war_records_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.war_records_id_seq OWNER TO postgres;

--
-- Name: war_records_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.war_records_id_seq OWNED BY public.war_records.id;


--
-- Name: war_tags; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.war_tags (
    clan_tag text NOT NULL,
    war_tags text[]
);


ALTER TABLE public.war_tags OWNER TO postgres;

--
-- Name: tournaments id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tournaments ALTER COLUMN id SET DEFAULT nextval('public.tournaments_id_seq'::regclass);


--
-- Name: war_attacks id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_attacks ALTER COLUMN id SET DEFAULT nextval('public.war_attacks_id_seq'::regclass);


--
-- Name: war_missed_attacks id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_missed_attacks ALTER COLUMN id SET DEFAULT nextval('public.war_missed_attacks_id_seq'::regclass);


--
-- Name: war_records id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_records ALTER COLUMN id SET DEFAULT nextval('public.war_records_id_seq'::regclass);


--
-- Name: channel_link channel_link_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.channel_link
    ADD CONSTRAINT channel_link_pk PRIMARY KEY (channel_id);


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
-- Name: clan_super_troops_board clan_super_troops_board_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_super_troops_board
    ADD CONSTRAINT clan_super_troops_board_pk PRIMARY KEY (clan_tag);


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
-- Name: clan_embed clanmessage_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_embed
    ADD CONSTRAINT clanmessage_pk PRIMARY KEY (clan_tag);


--
-- Name: disabled_channels disabled_channels_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.disabled_channels
    ADD CONSTRAINT disabled_channels_pkey PRIMARY KEY (channel_id);


--
-- Name: guilds_config guilds_prefix_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.guilds_config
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
-- Name: tournaments tournament_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tournaments
    ADD CONSTRAINT tournament_pk PRIMARY KEY (id);


--
-- Name: users_config users_config_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users_config
    ADD CONSTRAINT users_config_pk PRIMARY KEY (user_id);


--
-- Name: war_attacks war_attacks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_attacks
    ADD CONSTRAINT war_attacks_pkey PRIMARY KEY (id);


--
-- Name: war_attacks war_attacks_prep_start_time_clan_tag_attack_order_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_attacks
    ADD CONSTRAINT war_attacks_prep_start_time_clan_tag_attack_order_key UNIQUE (prep_start_time, clan_tag, attack_order);


--
-- Name: war_missed_attacks war_missed_attacks_clan_tag_prep_start_time_player_tag_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_missed_attacks
    ADD CONSTRAINT war_missed_attacks_clan_tag_prep_start_time_player_tag_key UNIQUE (clan_tag, prep_start_time, player_tag);


--
-- Name: war_missed_attacks war_missed_attacks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_missed_attacks
    ADD CONSTRAINT war_missed_attacks_pkey PRIMARY KEY (id);


--
-- Name: war_records war_records_clan_tag_opponent_tag_end_time_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_records
    ADD CONSTRAINT war_records_clan_tag_opponent_tag_end_time_key UNIQUE (clan_tag, opponent_tag, end_time);


--
-- Name: war_records war_records_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_records
    ADD CONSTRAINT war_records_pk PRIMARY KEY (id);


--
-- Name: war_tags war_tags_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.war_tags
    ADD CONSTRAINT war_tags_pk PRIMARY KEY (clan_tag);


--
-- PostgreSQL database dump complete
--

