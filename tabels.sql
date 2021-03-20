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
-- Name: clan_cg_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_cg_board (
    guild_name character varying(50),
    guild_id bigint,
    channel_name character varying(50),
    channel_id bigint,
    message_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20)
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
    clan_tag character varying(20)
);


ALTER TABLE public.clan_donation_board OWNER TO postgres;

--
-- Name: clan_donation_logs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_donation_logs (
    id integer NOT NULL,
    guild_id bigint,
    channel_id bigint,
    toggle boolean,
    type text,
    clan_tag text NOT NULL,
    clan_name text,
    detailed text,
    in_event boolean DEFAULT false,
    "interval" interval DEFAULT ((0 || ' minutes'::text))::interval
);


ALTER TABLE public.clan_donation_logs OWNER TO postgres;

--
-- Name: clan_donation_logs_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.clan_donation_logs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.clan_donation_logs_id_seq OWNER TO postgres;

--
-- Name: clan_donation_logs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.clan_donation_logs_id_seq OWNED BY public.clan_donation_logs.id;


--
-- Name: clan_games_points; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_games_points (
    player_name character varying(20),
    player_tag character varying(16) NOT NULL,
    cg_point bigint,
    month character varying(12),
    new_points bigint,
    last_updated timestamp without time zone,
    clan_name character varying(20),
    clan_tag character varying(15)
);


ALTER TABLE public.clan_games_points OWNER TO postgres;

--
-- Name: clan_last_online_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_last_online_board (
    guild_name character varying(50),
    guild_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20),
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
    clan_tag character varying(20)
);


ALTER TABLE public.clan_member_log OWNER TO postgres;

--
-- Name: clan_trophies_board; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.clan_trophies_board (
    guild_name character varying(50),
    guild_id bigint,
    clan_name character varying(20),
    clan_tag character varying(20),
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
    clan_tag character varying(20),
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
    clan_tag character varying(20),
    requirements text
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
    last_updated timestamp without time zone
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
-- Name: clan_donation_logs id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_donation_logs ALTER COLUMN id SET DEFAULT nextval('public.clan_donation_logs_id_seq'::regclass);


--
-- Data for Name: blacklisted_guilds; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.blacklisted_guilds (guild_id, guild_name, reason) FROM stdin;
\.


--
-- Data for Name: blacklisted_users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.blacklisted_users (user_id, user_name, reason) FROM stdin;
753235286066200596	NiCk	abc
\.


--
-- Data for Name: clan_cg_board; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_cg_board (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag) FROM stdin;
\.


--
-- Data for Name: clan_donation_board; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_donation_board (guild_name, guild_id, channel_name, channel_id, message_id, message_id_2, clan_name, clan_tag) FROM stdin;
\.


--
-- Data for Name: clan_donation_logs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_donation_logs (id, guild_id, channel_id, toggle, type, clan_tag, clan_name, detailed, in_event, "interval") FROM stdin;
1	761282970983596072	787708272848666655	t	donation	#8UQC2RVY	\N	detailed	t	00:00:00
2	761282970983596072	761283707398258728	t	donation	#LVLY9CCY	\N	detailed	t	00:00:00
3	761282970983596072	761283707398258728	t	donation	#9QCP0LLR	\N	detailed	t	00:00:00
\.


--
-- Data for Name: clan_games_points; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_games_points (player_name, player_tag, cg_point, month, new_points, last_updated, clan_name, clan_tag) FROM stdin;
\.


--
-- Data for Name: clan_last_online_board; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_last_online_board (guild_name, guild_id, clan_name, clan_tag, channel_name, channel_id, message_id, sunday, monday, tuesday, wednesday, thursday, friday, saturday) FROM stdin;
Clash Freak Test Server	761282970983596072	The Order	#2PP	🛠workshop	\N	818884092555690014	0	0	0	0	0	0	0
Clash Freak Test Server	761282970983596072	LWF Fortress	#LVLY9CCY	🛠workshop	\N	818880855161438258	0	0	0	0	0	0	0
Clash Freak Test Server	761282970983596072	No WaR	#8UQC2RVY	🛠workshop	\N	818880907938758676	10	26	14	84	354	13	47
\.


--
-- Data for Name: clan_member_log; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_member_log (guild_name, guild_id, channel_name, channel_id, clan_name, clan_tag) FROM stdin;
Clash Freak Test Server	761282970983596072	discussion-room	\N	LWF Fortress	#LVLY9CCY
Clash Freak Test Server	761282970983596072	test	\N	No WaR	#8UQC2RVY
\.


--
-- Data for Name: clan_trophies_board; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_trophies_board (guild_name, guild_id, clan_name, clan_tag, channel_name, channel_id, message_id) FROM stdin;
\.


--
-- Data for Name: clan_ver_conf; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_ver_conf (guild_name, guild_id, clan_name, clan_tag, state) FROM stdin;
\.


--
-- Data for Name: clan_war_feed; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clan_war_feed (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, update, cwl, message_1, message_2, message_3, message_4, message_5, message_6, message_7, missed_message) FROM stdin;
Clash Freak Test Server	761282970983596072	🛠workshop	\N	\N	test	#2LPUVUYLY	t	\N	\N	\N	\N	\N	\N	\N	\N	\N
Clash Freak Test Server	761282970983596072	🛠workshop	\N	\N	LWF Fortress	#LVLY9CCY	t	\N	815932276973109319	\N	\N	\N	\N	\N	\N	\N
Clash Freak Test Server	761282970983596072	🛠workshop	\N	\N	HINDUSTAN	#2GQ0UGV2	t	\N	817498772883636294	\N	\N	\N	\N	\N	\N	\N
\.


--
-- Data for Name: clanmessage; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clanmessage (guild_name, guild_id, channel_name, channel_id, message_id, clan_name, clan_tag, requirements) FROM stdin;
Clash Freak Test Server	761282970983596072	🛠workshop	3543	814502959693692978	LWF Fortress	#LVLY9CCY	\N
\.


--
-- Data for Name: clans; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.clans (guild_id, user_id, tag, clan_name) FROM stdin;
761282970983596072	554882868091027456	#LVLY9CCY	LWF Fortress
\.


--
-- Data for Name: disabled_channels; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.disabled_channels (guild_id, user_id, channel_id) FROM stdin;
\.


--
-- Data for Name: guilds_prefix; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.guilds_prefix (guild_id, guild_prefix) FROM stdin;
\.


--
-- Data for Name: last_online_data; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.last_online_data (clan_name, clan_tag, player_name, player_tag, last_updated) FROM stdin;
The Order	#2PP	edgardo	#2CQQQ9V82	\N
The Order	#2PP	a4style	#9LPVGY80	\N
The Order	#2PP	nwobigboy	#CCUP	\N
The Order	#2PP	Sankar	#922VRVCUV	\N
The Order	#2PP	victor	#LCQCLVYUC	\N
The Order	#2PP	Timboslice	#LV090L0UP	\N
The Order	#2PP	Balázs	#9229YVU0R	\N
The Order	#2PP	derby jio	#LPVLU0R2J	\N
The Order	#2PP	Toaster	#PLPGJ0C2Q	\N
LWF Fortress	#LVLY9CCY	mgup	#8YJ8CRQVG	\N
LWF Fortress	#LVLY9CCY	A.C.	#2GP082L	\N
LWF Fortress	#LVLY9CCY	Leegion of Dman	#QPGYQ2GQ	\N
LWF Fortress	#LVLY9CCY	mg2	#YCYR98YPP	\N
LWF Fortress	#LVLY9CCY	MARK MARK MARK 	#9Y2LQR2U	\N
LWF Fortress	#LVLY9CCY	Asaf	#P0828J8V	\N
LWF Fortress	#LVLY9CCY	Hinz	#QR8J0QUP	\N
Caz's Legion	#9QCP0LLR	Goshawk	#Y20UR9JU9	\N
LWF Fortress	#LVLY9CCY	dhe	#YQCYPV8P	\N
LWF Fortress	#LVLY9CCY	lilly	#9VYJ0988	\N
LWF Fortress	#LVLY9CCY	Sahil	#CJQ9GLQY	\N
LWF Fortress	#LVLY9CCY	CHOCOLATE.xD	#8JJ0892VU	\N
LWF Fortress	#LVLY9CCY	*DJ William*	#9RQC0LLQY	\N
LWF Fortress	#LVLY9CCY	ROMONOF	#8PCY09V02	\N
LWF Fortress	#LVLY9CCY	Vishy....!!	#LV9P80JL	\N
The Order	#2PP	RANDGAMER	#2G0LU99J	2021-03-09 16:55:23.254444
Black Moon	#PPYQVY8U	[BM]♠Trollman♠	#YPQPRJ98	\N
LWF Fortress	#LVLY9CCY	kashif	#8C209YJ0L	2021-03-10 10:07:02.479171
LWF Fortress	#LVLY9CCY	ad1gjm	#YPGL2UY	2021-03-10 10:35:31.946404
LWF Fortress	#LVLY9CCY	wek	#QVYGPQ92	2021-03-10 10:35:31.981229
The Order	#2PP	victor	#PQGVPRUYQ	\N
The Order	#2PP	ДЕД-ДОЕД	#92YQUULRL	\N
The Order	#2PP	PHILOTECH I	#LUP20C0G	\N
The Order	#2PP	敬一	#Y88PQJJ0V	\N
The Order	#2PP	AJ	#9PY82CVQC	\N
The Order	#2PP	andrea2	#P9QQ0Q8P2	\N
The Order	#2PP	Aiden	#9YQUQRGQC	\N
The Order	#2PP	gauss	#Y0CP228V	\N
The Order	#2PP	JOHN WICK	#YQRYJCRGQ	\N
The Order	#2PP	AGYAT	#9ULCVRQJR	\N
The Order	#2PP	Brandon	#Y2U0G9UU	\N
The Order	#2PP	paintWhisky	#89R0LP02	\N
The Order	#2PP	Kuldip Soni	#LP8LC9QL2	\N
The Order	#2PP	M A R T I N MC	#8U0C0GPC8	\N
Pro clan	#2LP9YRGJQ	JATIN PALYAL	#YJVG8VU8U	\N
The Order	#2PP	JackBlue	#P0J2CCYG0	\N
The Order	#2PP	Andrea	#2QJR9ULVQ	\N
The Order	#2PP	light	#LCU2LG20Y	\N
The Order	#2PP	Knight Rider	#9U0UUYRL8	\N
The Order	#2PP	-~<pk 93>~-	#RQQPYGV	\N
The Order	#2PP	Splash	#V9QPUQRV	\N
The Order	#2PP	kingalok	#L8LPPJVCY	\N
The Order	#2PP	Arpit	#28982L8CQ	\N
LWF Fortress	#LVLY9CCY	STONER KID	#90CG2J0PC	\N
LWF Fortress	#LVLY9CCY	AWESOME.xD	#PCQUYQRLU	\N
blu geis	#298CVPCGP	Badger||	#PJ8QV9889	\N
\N	\N	smart	#9QPGYR8RR	\N
LWF Fortress	#LVLY9CCY	HATAKE BHASH	#2CJGUGVJ2	\N
LWF Fortress	#LVLY9CCY	Jay	#G0JPPPQ9	\N
LWF Fortress	#LVLY9CCY	@YUSH PATEL	#9GYC9QYLC	\N
LWF Fortress	#LVLY9CCY	TheJacksonDude	#LRVPPV8VG	\N
No WaR	#8UQC2RVY	bwlee	#YQ9V2QY8	\N
No WaR	#8UQC2RVY	Kadmus06	#2G8R2C88	\N
No WaR	#8UQC2RVY	TomTom	#9QQYL2QP	\N
No WaR	#8UQC2RVY	Trevor	#Q2VR909G	\N
No WaR	#8UQC2RVY	katty	#9JJQVG08L	\N
No WaR	#8UQC2RVY	veerbhadra	#8L2908Y99	\N
No WaR	#8UQC2RVY	jake	#9PV8QRP2C	\N
No WaR	#8UQC2RVY	Okazaki	#2RJQYU0PL	\N
No WaR	#8UQC2RVY	Snaik.gif	#9JJU9RQ22	\N
No WaR	#8UQC2RVY	mi max	#P02YUU8U2	\N
No WaR	#8UQC2RVY	COC2015	#P2V0PV28L	\N
No WaR	#8UQC2RVY	Shreader	#29CYRRJ0C	\N
mass farming	#P9RLV9QP	miss mac	#PG292JJP	\N
No WaR	#8UQC2RVY	Destroyer!!!	#2R9UVY0U	\N
No WaR	#8UQC2RVY	Fireball 7	#22PQ8VJRR	\N
No WaR	#8UQC2RVY	KrAtoS	#9UGPQCG9Y	\N
No WaR	#8UQC2RVY	brandon	#LGVR0JGV	\N
No WaR	#8UQC2RVY	Pineapple	#9JUG2R9YJ	\N
No WaR	#8UQC2RVY	@Adarsh	#YP2GC9JR8	\N
No WaR	#8UQC2RVY	PRABIN	#98UG9RRCP	\N
No WaR	#8UQC2RVY	SUBHAN MHB	#8Y82YQ28L	\N
No WaR	#8UQC2RVY	➖‼️TheХмan‼️➖	#L9VL0VJQ	\N
No WaR	#8UQC2RVY	Capt. Barbossa	#PCQRL2Y9Y	\N
No WaR	#8UQC2RVY	aditya	#YQQP290PJ	\N
No WaR	#8UQC2RVY	King Boggus	#288J0PQJ0	\N
\N	\N	Ķ Î Ň Ğ	#9CJGURLPJ	\N
No WaR	#8UQC2RVY	D'Teach	#90GPYQVRU	\N
-THE PRIDE-	#LQG8R0VV	Arun G	#YUVRVUC0P	\N
No WaR	#8UQC2RVY	ṠṪÄṚḶÖṚḊ	#98CLJ00GC	\N
No WaR	#8UQC2RVY	SWADESH	#92UPLLUGC	\N
No WaR	#8UQC2RVY	alfie2	#LU8GYVCJY	\N
No WaR	#8UQC2RVY	seantemi	#2Q8P02CC0	\N
No WaR	#8UQC2RVY	ben	#LGCVQPL90	\N
No WaR	#8UQC2RVY	jeelan basha	#8GR92CYLQ	2021-03-09 16:41:13.562052
No WaR	#8UQC2RVY	kieran03	#VGJ89880	2021-03-10 10:34:00.471988
No WaR	#8UQC2RVY	jpbraido	#2CVJCLYP	2021-03-10 10:42:07.243508
No WaR	#8UQC2RVY	Kadmus	#9C88VULLQ	2021-03-10 10:46:15.13765
LWF Fortress	#LVLY9CCY	ajit	#VVJL0928	\N
LWF Fortress	#LVLY9CCY	GUIDING ANGEL	#9RV0QU98C	\N
LWF Fortress	#LVLY9CCY	DeadMan	#9820P9UY8	\N
LWF Fortress	#LVLY9CCY	Luffy	#2GCVQJ0YL	\N
LWF Fortress	#LVLY9CCY	GAURAV KALANI	#9PGL2QGUL	\N
LWF Fortress	#LVLY9CCY	POCKET.xD	#9GCG2PRJU	\N
LWF Fortress	#LVLY9CCY	OMEGA	#PJPUGUUL9	\N
LWF Fortress	#LVLY9CCY	heena	#GRL0L0L0	\N
LWF Fortress	#LVLY9CCY	Shakir	#CRQQVRRJ	\N
LWF Fortress	#LVLY9CCY	DragonSlayerTTV	#8VRJ2J0JC	\N
blu geis	#298CVPCGP	Badger	#JVG99GR0	\N
LWF Fortress	#LVLY9CCY	LOCKET.xD	#9ULYC8V9G	\N
LWF Fortress	#LVLY9CCY	dark knight	#2RL9C2LQU	\N
......	#2PG2YV20R	Badger	#YLQQUCL0Q	\N
\N	\N	Justin	#8L8RUG0Y0	\N
No WaR	#8UQC2RVY	DHEERAJ	#2GY8VGQ90	\N
LWF Fortress	#LVLY9CCY	PHOENIX	#PCR8GVGJ9	\N
LWF Fortress	#LVLY9CCY	Fränz	#GQLCU9CU	\N
LWF Fortress	#LVLY9CCY	CAPT. BARBOSSA	#8R28JUUQJ	\N
LWF Fortress	#LVLY9CCY	jam	#299P89YJ	\N
LWF Fortress	#LVLY9CCY	Monkey D Luffy	#908JYQ0CV	\N
LWF Fortress	#LVLY9CCY	vishy..!	#9QLVYJGU	\N
LWF Fortress	#LVLY9CCY	Falcon	#PJ0YJGUPC	\N
LWF Fortress	#LVLY9CCY	oli baby :)	#P9GJQYQJV	\N
LWF Fortress	#LVLY9CCY	bholu	#PQ8P80UYG	\N
warheads	#PJYPYG9P	JEROME IVERSON	#2PPJGQUJ0	\N
No WaR	#8UQC2RVY	alfie	#GUPC0QR0	\N
No WaR	#8UQC2RVY	Justin	#99RJQJCGY	\N
No WaR	#8UQC2RVY	Master B	#UQ8YJV9C	\N
No WaR	#8UQC2RVY	chewey	#YJVCLVVL	\N
No WaR	#8UQC2RVY	THOR	#QG2Q0JCG	\N
No WaR	#8UQC2RVY	usman	#8GRJLY0YU	\N
No WaR	#8UQC2RVY	The rider	#2UQCLPC8Q	\N
No WaR	#8UQC2RVY	AndreaSennin	#CUG82CPV	\N
No WaR	#8UQC2RVY	Wayne-gor	#20C0VQ982	\N
\N	\N	vipinvip08	#P9PRPRV2U	\N
\.


--
-- Data for Name: players; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.players (guild_id, user_id, tag, player_name) FROM stdin;
\.


--
-- Data for Name: players_test; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.players_test (player_tag, fake_clan_tag) FROM stdin;
\.


--
-- Name: clan_donation_logs_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.clan_donation_logs_id_seq', 1, false);


--
-- Name: clan_donation_logs clan_donation_logs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_donation_logs
    ADD CONSTRAINT clan_donation_logs_pkey PRIMARY KEY (clan_tag);


--
-- Name: clan_games_points clan_games_points_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_games_points
    ADD CONSTRAINT clan_games_points_pkey PRIMARY KEY (player_tag);


--
-- Name: clan_ver_conf clan_ver_conf_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.clan_ver_conf
    ADD CONSTRAINT clan_ver_conf_pk PRIMARY KEY (clan_tag);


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
-- Name: last_online_data last_online_data_pk; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.last_online_data
    ADD CONSTRAINT last_online_data_pk PRIMARY KEY (player_tag);


--
-- Name: players players_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.players
    ADD CONSTRAINT players_pkey PRIMARY KEY (tag);


--
-- PostgreSQL database dump complete
--

