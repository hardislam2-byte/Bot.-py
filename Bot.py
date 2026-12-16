import os
import sys
import json
import time
import base64
import asyncio
import binascii
import threading
from datetime import datetime, date, time as dt_time
from collections import OrderedDict

import aiohttp
import requests
import urllib3
from flask import Flask, request, jsonify
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
from google.protobuf.message import DecodeError

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.request import HTTPXRequest

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BOT_TOKEN = "9291177619:AAFS8dgE1YXm9KPtJ3zYQ8rWut7_vym0BKI"
ADMIN_IDS = [7198261235]
DEVELOPER_USERNAME = "@BL_7xx"

VALID_API_KEYS = {
    "ZEXXY",
    "Anurag",
    "TYNEX"
}

API_DAILY_LIMIT = 200
DEFAULT_LIKE_REQUESTS = 100
SERVER_PORT = 5000

_sym_db = _symbol_database.Default()
_pool = _descriptor_pool.Default()


def _build_embedded_protos():
    desc_like = _pool.AddSerializedFile(
        b'\n\nlike.proto"\x23\n\x04like\x12\x0b\n\x03uid\x18\x01 \x01(\x03\x12\x0e\n\x06region\x18\x02 \x01(\tb\x06proto3'
    )
    ns_like = {}
    _builder.BuildMessageAndEnumDescriptors(desc_like, ns_like)
    _builder.BuildTopDescriptorsAndMessages(desc_like, "embedded_like_pb2", ns_like)

    desc_uid = _pool.AddSerializedFile(
        b'\n\x13uid_generator.proto"0\n\ruid_generator\x12\x0f\n\x07saturn_\x18\x01 \x01(\x03\x12\x0e\n\x06garena\x18\x02 \x01(\x03\x62\x06proto3'
    )
    ns_uid = {}
    _builder.BuildMessageAndEnumDescriptors(desc_uid, ns_uid)
    _builder.BuildTopDescriptorsAndMessages(desc_uid, "embedded_uid_pb2", ns_uid)

    desc_visit = _pool.AddSerializedFile(
        b'\n\x11visit_count.proto\x12\x05proto"e\n\tBasicInfo\x12\x0b\n\x03UID\x18\x01 \x01(\x03\x12\x16\n\x0ePlayerNickname\x18\x03 \x01(\t\x12\x14\n\x0cPlayerRegion\x18\x05 \x01(\t\x12\x0e\n\x06Levels\x18\x06 \x01(\x03\x12\r\n\x05Likes\x18\x15 \x01(\x03"-\n\x04Info\x12%\n\x0b\x41ccountInfo\x18\x01 \x01(\x0b\x32\x10.proto.BasicInfob\x06proto3'
    )
    ns_visit = {}
    _builder.BuildMessageAndEnumDescriptors(desc_visit, ns_visit)
    _builder.BuildTopDescriptorsAndMessages(desc_visit, "embedded_visit_pb2", ns_visit)

    return ns_like["like"], ns_uid["uid_generator"], ns_visit["Info"]


LikeProto, UidGeneratorProto, InfoProto = _build_embedded_protos()

EMBEDDED_ACCOUNTS = [
  "4696076718:BASHANT_CODEX_I6RUM",
  "4418931053:3_HIPE2_BY_SPIDEERIO_GAMING_3KY6T",
  "4584306712:UDITGAMING_GRZ59",
  "4694864325:7C36E6113D6C3D7988BAB9D9EFB665BD5AC75A0657BC4E6731BE8F3224D31CA9",
  "4719901937:BASHANT_EXPHIZSVXMXX",
  "4675302711:JAMIULGAMINGP7H0W",
  "4765582625:B0C8FF3EE2C93E21F07F461E6AF3D1AD054EA88E80120776593BD21968865047",
  "4421077183:JOBAYAR_CODX-3EPTG8ST6",
  "4383900303:morshed_IW8DF_BY_SPIDEERIO_GAMING_PPXUU",
  "4421076861:JOBAYAR_CODX-ZMTDU0LI5",
  "5469609812:61A8AE354C0246581E60C555C70FBCAFE7F3F13034BED5CA5B7762265125B720",
  "4584298381:UDITGAMING_HKI1E",
  "4766069970:AD809ABD0AB030151C1A09E12BB92BD7B820EE068223464BBFDCE4A694B91B7B",
  "4750375312:Bashant_codexBYSTARGMRrPJYIVJP",
  "4701996712:Lizard_CODEX_W28SA",
  "4568757835:1E87BCFD6D920907972851E8C01C74CF413AE44DD189D4670147FD6A7CBAA04F",
  "4696076727:BASHANT_CODEX_RN2H8",
  "4702496309:Lizard_CODEX_7ST6D_RIZER_NSB7A",
  "4383901451:morshed_EMU2K_BY_SPIDEERIO_GAMING_ZC4D1",
  "4584301951:UDITGAMING_5R6UN",
  "4584306657:UDITGAMING_5G5UR",
  "4584306815:UDITGAMING_IJP84",
  "4383901459:morshed_I54A1_BY_SPIDEERIO_GAMING_I3807",
  "4383900489:morshed_DBQIS_BY_SPIDEERIO_GAMING_WTPNH",
  "4827377693:XANAF_LEGACY_XOBQ",
  "4344433352:LIKE_6VEK9_BY_SPIDEERIO_GAMING_ENMNS",
  "4584306641:UDITGAMING_ICS95",
  "4750375316:Bashant_codexBYSTARGMRx1iFTAG4",
  "4383901284:morshed_SB9K8_BY_SPIDEERIO_GAMING_P4U8Z",
  "4702496306:Lizard_CODEX_7ST6D_RIZER_7D1AB",
  "4690141758:UDITGAMING_QEMV1",
  "4759356529:XANFLGBYSTARGMRHg8FTd6j",
  "4584307002:UDITGAMING_2LZ6W",
  "4383900620:morshed_5WPJJ_BY_SPIDEERIO_GAMING_IBCW5",
  "4584301282:UDITGAMING_2NBGY",
  "4607333554:UDITGAMING_KXRTY",
  "4765574631:3775EF3FCE7AEC8F82DFD10487765382DDF4FAF0E7B01A6122622FA67502C816",
  "4765428125:10D61AEAC1A85353CBD38944BA8CFA9B2506086387B25B60BC1EB48A74C2324B",
  "4644002093:CE34DEF47A97611216813D977E039F2A5060A94B21FE4C5F75173A7100A5BA42",
  "4827377175:XANAF_LEGACY_TVQR",
  "5472859420:FB543A75FE13B727D0C33DA52FC2CDC45065353CFC62B0E50228BEA1A4266B4B",
  "5489147359:D0CAEB26BD7720ADBE40CBAA4AE99C2D90D7AC60C75ACF5F94FD5656BCE64E68",
  "4690658644:JAMIULGAMINGT22S5",
  "4383900462:morshed_L0M93_BY_SPIDEERIO_GAMING_GCB2Y",
  "4690142076:UDITGAMING_PQ48V",
  "4584298916:UDITGAMING_NIG3U",
  "4776264433:JHS_JAHID_X_EMPIRE_e0obYInn",
  "4584301440:UDITGAMING_81UH6",
  "4701996744:Lizard_CODEX_7ST6D",
  "4421076580:JOBAYAR_CODX-PQ76GJK2G",
  "4763279049:2B99CDA828777E07C2ED4FA26B57B62031929116F61F4F0631A2EF8DE05B411C",
  "4584299672:UDITGAMING_HYB1D",
  "4789150544:XANAF_LEGACY_GFJK",
  "4383900636:morshed_HIJ1M_BY_SPIDEERIO_GAMING_2SQV7",
  "4332046740:D19552DFB92F3B84D8FAD468C43E62BB46E81C7464ED37A19A2A5E0A854853E0",
  "4764416787:794718B93F4F480A8CEDE5D25449D1F3FB5DF22D3847A46555B3E03DB2C9B4C4",
  "4330667050:F71939BE763338DDDCE8E1DDC74EDDD8881207F672B0FDB2C4A3541D7D914622",
  "4582101875:UDITGAMING45_4Y1A6",
  "4690142028:UDITGAMING_MQCA3",
  "4584306314:UDITGAMING_AAYL3",
  "4696085945:BASHANT_CODEX_0PGBK",
  "5150339753:C94E953DEF40930791F05D47DCBD57F444CFEE3C16ECFA63D2A14D46B0BD8609",
  "4383901610:morshed_DDEDN_BY_SPIDEERIO_GAMING_7CBJS",
  "4750375321:Bashant_codexBYSTARGMRV3U9iwco",
  "4612080196:FFACCFMS1S1YHF-GUEST_FF",
  "4827381830:XANAF_LEGACY_0TDP",
  "4582103149:UDITGAMING45_JLCB5",
  "4421076364:JOBAYAR_CODX-KXRQ2GEWL",
  "4421074847:JOBAYAR_CODX-5MFK4EXFP",
  "4759355651:XANFLGBYSTARGMR6xIaBsA0",
  "4675302716:JAMIULGAMING313FA",
  "4582103179:UDITGAMING45_RXOE1",
  "4827442186:XANAF_LEGACY_IXU7",
  "4696076714:BASHANT_CODEX_GZDAR",
  "4383900649:morshed_18MZX_BY_SPIDEERIO_GAMING_H5HEV",
  "4584297430:UDITGAMING_QO27X",
  "4827415932:XANAF_LEGACY_G72Z",
  "4759356159:XANFLGBYSTARGMRkWK4PdaC",
  "4838282005:XANAF_LEGACY_SKC1",
  "4695711518:FFACCIFJLACVHH-GUEST_FF",
  "4678636062:AEF82F4CB9C37CB25975AB584FE6DD56E30F78F9F10382B5B3795FC90C01676B",
  "4383900165:morshed_G1VME_BY_SPIDEERIO_GAMING_7UH2T",
  "4690141965:UDITGAMING_HNG06",
  "4582103581:UDITGAMING45_NPQ2R",
  "4838196646:XANAF_LEGACY_QYQL",
  "4759355691:XANFLGBYSTARGMRSwyv3Sh9",
  "5254449027:DFDC7889FCEC842B14F782B7D7276138514863D6FCA276DA6F2741D21F5C4F4B",
  "4582103646:UDITGAMING45_8YS7P",
  "4144515546:7B33CFD25A1E9B1AFB7FB8DFBE8FF60D4BFA5F726D1FDC326795C5EBCD72953D",
  "4383900924:morshed_BVB7B_BY_SPIDEERIO_GAMING_BVOLY",
  "4701996753:Lizard_CODEX_WU5JG",
  "5254376869:EDEFDCD9CC100CCF1245C010CD75CD7ED0F6842BBB605E6E224FFA3F287CFC91",
  "4776264560:JHS_JAHID_X_EMPIRE_YogPlWvh",
  "5955134729:1AA497286139E0DFD6FDDF9531B7BF789054336CAF19402579959228C65A92BE",
  "4838205619:XANAF_LEGACY_9J0F",
  "4827381884:XANAF_LEGACY_7EGD",
  "4719908936:BASHANT_EXP7LUJ5TS4T",
  "4827382023:XANAF_LEGACY_9AH0",
  "5315513465:2B45483222FB1EBF7E6B3CFB322FF82AA572F64CD0CF718A84FB0EF012EAE5F4",
  "4383900793:morshed_LW9L1_BY_SPIDEERIO_GAMING_HRDS2",
  "5952593384:77C524252ABE8E49D001DB5397F298CB0836EBDE4F11F77B7227CCDBF7557621",
  "4827437780:XANAF_LEGACY_FZ3I",
  "4835813135:XANAF_LEGACY_8AE9",
  "4383901625:morshed_JK8TM_BY_SPIDEERIO_GAMING_X514B",
  "4824446724:XANAF_LEGACY_Y1TD",
  "4827432532:XANAF_LEGACY_J0JR",
  "4827436299:XANAF_LEGACY_AOTR",
  "4612080406:FFACCPDPW30LQ3-GUEST_FF",
  "4699752061:BASHANT_CODEX_BQTX6",
  "4160640661:147134311493F29F57BF1DD777C8D08370961FF5297747EB54C7C2BF9C19CFC6",
  "4789145681:XANAF_LEGACY_NAU0",
  "5880864901:5C4C1708BFF76E34A06C49B20865F540C8A7945C4788973AF5F9683E0F151AA2",
  "4565585280:470EDA07D316E6411D1A06B47D9500028B07F71754ECD4F0A107893A05B7A907",
  "4859604240:XANAF_LEGACY_CUDL",
  "4582103659:UDITGAMING45_L1UQS",
  "4582103967:UDITGAMING45_3SQBS",
  "4838173900:XANAF_LEGACY_VK8T",
  "5930965550:3DE707E86212A53B5F2970EA170EAF1A31498972F7B62F546C7AE0004A3517CD",
  "6034235590:5D2DA12DA1C22C0908D2A19F3A25895F824F37CA036F16DF0727D4D02EACEE42",
  "4838272733:XANAF_LEGACY_MZIV",
  "5254415836:9706C666009F64738DDF12D14B650CD6AE66D82DDB2C77A989AD8CA73EFB7C60",
  "4692741188:5B1BEE8B6F46DA0BB60F91966C3D472251C9A5B5002D41D0A03B686A58E5A795",
  "4750375319:Bashant_codexBYSTARGMRSurZmHUS",
  "5254344152:CD75C3409226550E30CD1A0AB4AAD35B2888764B22A1A85692FDC53D21EC718C",
  "6012235772:7FDA6E88AC8F72AFE9A0C364D6B47F2D700960B24C88001105955A4083E63D13",
  "6053247312:67AD5D23D368422EAF1327629E754CD6FB913CAE459ECEEBA8D615D47F2D4D87",
  "4859775635:XANAF_LEGACY_VJKF",
  "4859782802:XANAF_LEGACY_1KNW",
  "4784175756:XANAF_c63CyheE",
  "4838203613:XANAF_LEGACY_Q4LW",
  "4160640837:0A8906452E247DE4C82AE502E3F1C0CCB3752A57854E8D4202357F8034E2200F",
  "5909938235:280C18CFD14A9CAFE4BACAFC309049BDC6B0E5F592263E1F3FD1DB8766196C06",
  "6042694357:DFB2763FE81E769ECCCDD6F7BC2BE3F39F982A02D1E007799D0D343D6EBA4AB5",
  "4859574954:XANAF_LEGACY_U3QI",
  "4321470312:523D6CC36904E52EF05DB51240B43A1B3989551CEEE25CEFB3CA0F0E5E048416",
  "5955363915:C790A511A128D665DF9C69266553FE15E18E406948798C5EBF96115C17029967",
  "4827422375:XANAF_LEGACY_YYGV",
  "4784158196:XANAFLEGACY_0c8qxYjm",
  "4789149488:XANAF_LEGACY_PKIZ",
  "5964799536:B0771C7397587883ED69D85833C0135C44F09EA5E8099FEEDC74994B68CD6C7A",
  "5970685616:DBE3F16D2BB2BB80123E65FE96F32931B46BC36EFFAABF53547368E034B0D2C5",
  "4859782977:XANAF_LEGACY_S1V2",
  "5930101806:5DE9D59938A3F20BFD9B2814900D38FE6535059279CBB38C775B82DB099E07ED",
  "4859564284:XANAF_LEGACY_USCV",
  "4827433630:XANAF_LEGACY_VO6G",
  "4838262492:XANAF_LEGACY_OPN0",
  "6008813637:4821C35EC0617AA714AED74888FF0450A892CB1EED83C3B4C1B9E4EA058ADD41",
  "5288131728:9FF89CD522960ADFEC6EDF31E0BA15DB31AD0CE8B798B8CBB55E251F7CA6C454",
  "4584298896:UDITGAMING_SJ3EG",
  "4827440420:XANAF_LEGACY_MTKE",
  "5921180986:5AF10D349CD20A8FA54A6B87E547DEE6F085520976362C0E5ED8A0E1FB86290F",
  "5955585042:32C916E6FC7C4CD4213F33CC9FA731DB91CE97D03464B2121BB00BD17AD1744B",
  "4838252317:XANAF_LEGACY_F2BN",
  "5254619160:E438A27BAE04230630A0F4AAC1BAA26AD2EF9C6753E249B1B7FE6EFA9B0B25E0",
  "4827416342:XANAF_LEGACY_8OND",
  "4838211379:XANAF_LEGACY_HJQZ",
  "5988862265:FA4C6CD5B9A1438CCB287A15BE1AAAEC9EC1294798C032ECBB855ECDB2CF963B",
  "4827433529:XANAF_LEGACY_77DG",
  "5294807547:110FDC77D3DCB424FA316BC7F54789938B7233C998166CDDF4E57CDF8DDE7506",
  "4678698373:68A0D4D6068A292E83EC74234B3F0D5F70F14022C6A3179F73D2D4A7C5BC8FDB",
  "5952754585:364ADB5563DBFDAF92E739175CB2C3ACA5552BDB76DBCB8E29E3C302D1911E7C",
  "4838189689:XANAF_LEGACY_AWJF",
  "4789150782:XANAF_LEGACY_K4YS",
  "4321857679:00F91F742147C9B264014DE4B1177D3F0932429E5388C4D85AEA9A132D202356",
  "5254098090:D093F0ABC9899FC26DF166847DA5ADB05B914F379FE8DF89117918F06D7EBEC6",
  "5965125500:D77A33381357A83226589CC710C6819536C143689897A8F802775CD164D09EA4",
  "5974510150:3AAD8C19EFF99F6347673E151F95F940893158F75AEBC86511E1DC6D07B73350",
  "5254310909:4C4E7CC5F4614551DB6AA69BDD4639F769B8A290F10D78C9B6D6CE9399DD3B55",
  "4827380306:XANAF_LEGACY_XF62",
  "5289362806:782599B4CAE4D5BADDF5B2E120ECE5223069EE02E82775477E6E775C396F630F",
  "6049587566:05BA37C2AB9D574ABF2A135797C673286A25A4AB843234BB19C653222E6F05E7",
  "5960747829:BCF1AAFA325BD7C4428AE0405B82A529E2669F2E56DF09CCFFE81A9219D0C496",
  "5254556764:640F48D7D34D56D478C549D1919D7A6DC863332F46F41B0FB75BACA71D42F1D8",
  "4584307654:UDITGAMING_1TQ2Z",
  "4827374050:XANAF_LEGACY_XDBI",
  "5254173865:3DED2010B19C0D2FC3C074D4BE150011F22D8B7EAD5C6A9EE1F591629D58DFC6",
  "5315698359:95366303E40FB9CD6488775E884D84F72AD23B9433763CCDB5CE1F83A106E206",
  "5288799418:CB14BE273BFAB4660228BCADC041CF6C28921C35EFF1E16CF7F1665FA9D2CC88",
  "5923023492:F2E4E27F9CE46B64DF9C8AA2C01B386ECD2F532BC98CB3FBB94458E795D1149A",
  "4859545299:XANAF_LEGACY_9ADT",
  "5254055284:688C57170339DA62535000AC65D2638003578935C8C93F7CDA9C515BC69E26E9",
  "5948967622:8D150BA68651CB2E1D7ABE41D7DC79F93AD1D77F13445382F45C636C425EF088",
  "5254136576:42F63286C443D59D178BFFFF681D5D78A295051A9AC7004D8C7FFDECAA1628C4",
  "5989752236:C6BD6D942C0223D5AF6D76F1A291C3D4EB05546DB033E863ECCA6F94C9A929E5",
  "5881265509:3E6C51C05037CBB0544C0ECB7282EDD7E838E14B9D65A89D22AC764171A94BA5",
  "4859537146:XANAF_LEGACY_FXM2",
  "4582102774:UDITGAMING45_8LUYD",
  "5932222160:C2E51B4A4BEA3250E6E1F3FF39640DDC995E738786611A82E67F942A4FF9A283",
  "4859563039:XANAF_LEGACY_673E",
  "4584306444:UDITGAMING_751CG",
  "6006165925:2EBDA6F964D527EE0AC8C2BACA994BC34A13781CBDFB576455278DF08047A846",
  "5254277117:D349F0FB94FB9DA94DBD057C6E8F2610C33BB29980446214D18A2F769CC2D5B3",
  "5966774627:16429E70CB69602B82EDE5491C87FCA1BDE50231E871E26614A1F429FE877CA3",
  "6047633952:BBC77AC395C428BB377A70536591A94B69D6D6AD1F039A970E56EF59A7C98992",
  "5875540600:B3ED0FA6B8EA83DDDE191975D0E00B7B6C6D67F4B54061DCA0462D8C854BE444",
  "5997266663:9B0536F9D20E6E99FB2646B8671ACD68868F9CE9360654AB21B61EFEE0FA5C3D",
  "5315652229:4F8068E15F5B60451E250E221282FF6FEE290C69C688DF383B3EE6BF32AD09DF",
  "4678585291:B446C3BD037CCB9C0079AC2758D2007BE570D5F94FEFB4CE545624FD034810F9",
  "4859564746:XANAF_LEGACY_3TQF",
  "6023268421:AD117F73540DE2EF377E9F4D6F591DC44FAE98C8C369457E5C18F85622058A64",
  "5922866942:0C3F4275838DC2F5B4B1C6D036C23442135A2D7808D6011E1BDC96D9B73D9524",
  "4859563612:XANAF_LEGACY_3BZK",
  "5949990832:71B4C79C1AAA075D3D1A02E404BD5282660E8953A069C8A4FEECD2D1521382E8",
  "4320287874:EB3E52C0D997708286A597D52ECA4D04535EB454F99FB70D6A8C1DC07D9FDC53",
  "4320022940:B8FCB4126843464F457D15596B420CCDB764BFC2F6983B2957ABB61858309B24",
  "4661015426:MEHEDI-EIC89WV2E-BHAI",
  "4859575730:XANAF_LEGACY_FVXI",
  "4776264899:JHS_JAHID_X_EMPIRE_sNSxGJGr",
  "4859591349:XANAF_LEGACY_K1Z0",
  "5909159456:1633B7C1EFB3EB1276DEA7FE25F91F4B1FF3CB5C1CB5843FB91FE6FA6C9091F2",
  "4759355612:XANFLGBYSTARGMR41dv5RmC",
  "5967239758:A7B075C0F9D034C39DB53AB2BC66348F2632FBF6CC36E1DB39F7345EBBC45397",
  "5976263630:421975F08CF8B68E90DA93CB6C9729F89BE493DA7EA9AFDF415A75A37CDA62D3",
  "6001298432:7C662F5793FB336454B3F8E22FC6A59E6EBE65867BDB2338D4B2773C3F9A63A8",
  "6008416147:711666A8B069999202F099F90E498A8BE11D613FE1444243DEB0C7A9564AF2E9",
  "5283991744:DB70E7A4C78A08B405A1AA507417FDDFF1EFF942F1F51A46FA350C052E29EE1E",
  "5946681823:39991C245200599F573A447CB3F48C0A2518B9AEBD7E03283486130805345A34"
]

EMBEDDED_TOKENS = {
    "IND": [
        {"token": 'eyJhbGciOiJIUzI1NiIsInN2ciI6IjMiLCJ0eXAiOiJKV1QifQ.eyJhY2NvdW50X2lkIjoxOTQ0ODA3NDQ5OSwibmlja25hbWUiOiJZeWQyWjJaSUdRNFlUdz09Iiwibm90aV9yZWdpb24iOiJJTkQiLCJsb2NrX3JlZ2lvbiI6IklORCIsImV4dGVybmFsX2lkIjoiNDM5NmYxOGM5ZGU5YjViYTFiNDUyYTgwNTNkNzdiMDkiLCJleHRlcm5hbF90eXBlIjo0LCJwbGF0X2lkIjo0LCJjbGllbnRfdmVyc2lvbiI6IjIuMTMzLjIxIiwiY2xpZW50X3ZlcnNpb25fY29kZSI6IjIwMTkxMTg1MjciLCJlbXVsYXRvcl9zY29yZSI6MCwiaXNfZW11bGF0b3IiOmZhbHNlLCJjb3VudHJ5X2NvZGUiOiJJTiIsImV4dGVybmFsX3VpZCI6ODU3NjA0MDE4NCwicmVnX2F2YXRhciI6MTAyMDAwMDA3LCJzb3VyY2UiOjAsImxvY2tfcmVnaW9uX3RpbWUiOjE3OTc0MDQyODMsImNsaWVudF90eXBlIjowLCJzaWduYXR1cmVfbWQ1IjoiMWFjNGI4MGVjZjA0NzhhNDQyMDNiZjhmYWM2MTIwZjUiLCJ1c2luZ192ZXJzaW9uIjoyLCJyZWxlYXNlX2NoYW5uZWwiOiJhbmRyb2lkIiwicmVsZWFzZV92ZXJzaW9uIjoiT0I1NSIsImV4cCI6MTc5NzQzMzE4Mn0.F_gyQyFTx_qm0bJ6nX8FckrfAqHGaKZAIcNVg0fjUL4'},
        {"token": 'eyJhbGciOiJIUzI1NiIsInN2ciI6IjMiLCJ0eXAiOiJKV1QifQ.eyJhY2NvdW50X2lkIjoxOTQ0ODA3NDQ5OSwibmlja25hbWUiOiJZeWQyWjJaSUdRNFlUdz09Iiwibm90aV9yZWdpb24iOiJJTkQiLCJsb2NrX3JlZ2lvbiI6IklORCIsImV4dGVybmFsX2lkIjoiNDM5NmYxOGM5ZGU5YjViYTFiNDUyYTgwNTNkNzdiMDkiLCJleHRlcm5hbF90eXBlIjo0LCJwbGF0X2lkIjo0LCJjbGllbnRfdmVyc2lvbiI6IjIuMTMzLjIxIiwiY2xpZW50X3ZlcnNpb25fY29kZSI6IjIwMTkxMTg1MjciLCJlbXVsYXRvcl9zY29yZSI6MCwiaXNfZW11bGF0b3IiOmZhbHNlLCJjb3VudHJ5X2NvZGUiOiJJTiIsImV4dGVybmFsX3VpZCI6ODU3NjA0MDE4NCwicmVnX2F2YXRhciI6MTAyMDAwMDA3LCJzb3VyY2UiOjAsImxvY2tfcmVnaW9uX3RpbWUiOjE3OTc0MDQyODMsImNsaWVudF90eXBlIjowLCJzaWduYXR1cmVfbWQ1IjoiMWFjNGI4MGVjZjA0NzhhNDQyMDNiZjhmYWM2MTIwZjUiLCJ1c2luZ192ZXJzaW9uIjoyLCJyZWxlYXNlX2NoYW5uZWwiOiJhbmRyb2lkIiwicmVsZWFzZV92ZXJzaW9uIjoiT0I1NSIsImV4cCI6MTc5NzQzMzIyNn0.vPSvVebQWoP0gTwvYRVy59Qtt19nkyO6pMWV7MmdsYE'}
    ],
    "BD": [],
    "BR": []
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_FILES = {
    "allowed": os.path.join(BASE_DIR, "allowed_groups.json"),
    "stats": os.path.join(BASE_DIR, "daily_stats.json"),
    "users": os.path.join(BASE_DIR, "user_limits.json"),
    "config": os.path.join(BASE_DIR, "bot_config.json"),
    "accounts": os.path.join(BASE_DIR, "accounts.txt"),
    "token_bd": os.path.join(BASE_DIR, "token_bd.json"),
    "token_ind": os.path.join(BASE_DIR, "token_ind.json"),
    "token_br": os.path.join(BASE_DIR, "token_br.json"),
}

api_used_count = 0
bot_status = "on"
bot_mode = "public"
allowed_groups = {}
daily_stats = {}
user_limits = {}
bot_daily_limit = 2
like_batch_count = DEFAULT_LIKE_REQUESTS


def ensure_default_files():
    default_token_map = {
        "token_bd": EMBEDDED_TOKENS.get("BD", []),
        "token_ind": EMBEDDED_TOKENS.get("IND", []),
        "token_br": EMBEDDED_TOKENS.get("BR", []),
    }
    for key, default_list in default_token_map.items():
        if not os.path.exists(DATA_FILES[key]):
            with open(DATA_FILES[key], "w", encoding="utf-8") as f:
                json.dump(default_list, f, indent=2)

    if not os.path.exists(DATA_FILES["accounts"]):
        with open(DATA_FILES["accounts"], "w", encoding="utf-8") as f:
            f.write("\n".join(EMBEDDED_ACCOUNTS) + "\n")


def load_data():
    global allowed_groups, daily_stats, user_limits, bot_status, bot_mode, bot_daily_limit, like_batch_count, API_DAILY_LIMIT, ADMIN_IDS, DEVELOPER_USERNAME
    ensure_default_files()
    for key, target in [("allowed", "allowed_groups"), ("stats", "daily_stats"), ("users", "user_limits")]:
        try:
            with open(DATA_FILES[key], "r", encoding="utf-8") as f:
                val = json.load(f)
        except Exception:
            val = {}
        if target == "allowed_groups":
            allowed_groups = val if isinstance(val, dict) else {}
        elif target == "daily_stats":
            daily_stats = val if isinstance(val, dict) else {}
        else:
            user_limits = val if isinstance(val, dict) else {}

    try:
        with open(DATA_FILES["config"], "r", encoding="utf-8") as f:
            cfg = json.load(f)
            bot_status = cfg.get("status", "on")
            bot_mode = cfg.get("mode", "public")
            bot_daily_limit = int(cfg.get("limit", 2))
            like_batch_count = max(1, min(300, int(cfg.get("like_batch_count", DEFAULT_LIKE_REQUESTS))))
            API_DAILY_LIMIT = max(1, int(cfg.get("api_daily_limit", 200)))
            if cfg.get("admin_ids"):
                ADMIN_IDS = cfg["admin_ids"]
            if cfg.get("dev_username"):
                DEVELOPER_USERNAME = cfg["dev_username"]
    except Exception:
        bot_status, bot_mode, bot_daily_limit, like_batch_count = "on", "public", 2, DEFAULT_LIKE_REQUESTS


def save_all():
    with open(DATA_FILES["allowed"], "w", encoding="utf-8") as f:
        json.dump(allowed_groups, f, indent=2)
    with open(DATA_FILES["stats"], "w", encoding="utf-8") as f:
        json.dump(daily_stats, f, indent=2)
    with open(DATA_FILES["users"], "w", encoding="utf-8") as f:
        json.dump(user_limits, f, indent=2)
    with open(DATA_FILES["config"], "w", encoding="utf-8") as f:
        json.dump({
            "status": bot_status,
            "mode": bot_mode,
            "limit": bot_daily_limit,
            "like_batch_count": like_batch_count,
            "api_daily_limit": API_DAILY_LIMIT,
            "admin_ids": ADMIN_IDS,
            "dev_username": DEVELOPER_USERNAME
        }, f, indent=2)


def load_accounts():
    accounts = []
    if os.path.exists(DATA_FILES["accounts"]):
        with open(DATA_FILES["accounts"], "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if ":" in line:
                    uid, password = line.split(":", 1)
                    accounts.append({"uid": uid.strip(), "password": password.strip()})
    if not accounts:
        for line in EMBEDDED_ACCOUNTS:
            uid, password = line.split(":", 1)
            accounts.append({"uid": uid.strip(), "password": password.strip()})
    return accounts


def get_token_filepath(region):
    region = region.upper()
    if region == "IND":
        return DATA_FILES["token_ind"]
    elif region in {"BR", "US", "SAC", "NA"}:
        return DATA_FILES["token_br"]
    else:
        return DATA_FILES["token_bd"]


def load_tokens(region):
    region = region.upper()
    filepath = get_token_filepath(region)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            tokens = json.load(f)
            if isinstance(tokens, list) and len(tokens) > 0:
                return tokens
    except Exception as e:
        print(f"[!] Error loading {os.path.basename(filepath)}: {e}")
    bucket = "IND" if region == "IND" else ("BR" if region in {"BR", "US", "SAC", "NA"} else "BD")
    fallback = EMBEDDED_TOKENS.get(bucket, [])
    return fallback if fallback else None


def inspect_jwt_token(token_str):
    info = {"valid_format": False, "expired": None, "exp": None, "region": None, "account_id": None}
    if not isinstance(token_str, str):
        return info
    parts = token_str.split(".")
    if len(parts) != 3:
        return info
    try:
        payload_b64 = parts[1] + "=" * (-len(parts[1]) % 4)
        payload = json.loads(base64.urlsafe_b64decode(payload_b64).decode("utf-8", errors="replace"))
        if isinstance(payload, dict):
            info["valid_format"] = True
            info["region"] = payload.get("lock_region") or payload.get("noti_region")
            info["account_id"] = payload.get("account_id")
            exp_val = payload.get("exp")
            if isinstance(exp_val, (int, float)):
                info["exp"] = int(exp_val)
                info["expired"] = int(time.time()) >= int(exp_val)
    except Exception:
        pass
    return info


def encrypt_message(plaintext):
    try:
        key = b"Yg&tc%DEuh6%Zc^8"
        iv = b"6oyZDr22E3ychjM%"
        cipher = AES.new(key, AES.MODE_CBC, iv)
        padded_message = pad(plaintext, AES.block_size)
        encrypted_message = cipher.encrypt(padded_message)
        return binascii.hexlify(encrypted_message).decode("utf-8")
    except Exception as e:
        print(f"[!] Error encrypting message: {e}")
        return None


def create_protobuf_message(user_id, region):
    try:
        message = LikeProto()
        message.uid = int(user_id)
        message.region = region
        return message.SerializeToString()
    except Exception as e:
        print(f"[!] Error creating like protobuf: {e}")
        return None


def create_uid_protobuf(uid):
    try:
        message = UidGeneratorProto()
        message.saturn_ = int(uid)
        message.garena = 1
        return message.SerializeToString()
    except Exception as e:
        print(f"[!] Error creating uid protobuf: {e}")
        return None


def enc_uid(uid):
    protobuf_data = create_uid_protobuf(uid)
    if protobuf_data is None:
        return None
    return encrypt_message(protobuf_data)


def get_base_url(region):
    region = region.upper()
    if region == "IND":
        return "https://client.ind.freefiremobile.com"
    elif region in {"BR", "US", "SAC", "NA"}:
        return "https://client.us.freefiremobile.com"
    else:
        return "https://clientbp.ppmainecoonghj.com"


async def send_like_request(session, encrypted_uid, token, url):
    try:
        edata = bytes.fromhex(encrypted_uid)
        headers = {
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_Z01QD Build/PI)",
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Expect": "100-continue",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB56"
        }
        async with session.post(url, data=edata, headers=headers) as response:
            return {"status": response.status, "text": await response.text()}
    except Exception as e:
        return {"status": 0, "error": str(e)}


async def send_multiple_likes(uid, region, url, max_requests=None):
    req_count = max_requests if max_requests is not None else like_batch_count
    req_count = max(1, min(300, int(req_count)))
    protobuf_message = create_protobuf_message(uid, region)
    if protobuf_message is None:
        return []
    encrypted_uid = encrypt_message(protobuf_message)
    if encrypted_uid is None:
        return []
    tokens = load_tokens(region)
    if not tokens:
        return []

    connector = aiohttp.TCPConnector(limit=50, ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = []
        for i in range(req_count):
            token = tokens[i % len(tokens)].get("token", "")
            if token:
                tasks.append(send_like_request(session, encrypted_uid, token, url))
        return await asyncio.gather(*tasks, return_exceptions=True)


def get_player_info(encrypted_uid, region, token):
    try:
        url = f"{get_base_url(region)}/GetPlayerPersonalShow"
        edata = bytes.fromhex(encrypted_uid)
        headers = {
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_Z01QD Build/PI)",
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Expect": "100-continue",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB56"
        }
        response = requests.post(url, data=edata, headers=headers, verify=False, timeout=15)
        decoded = InfoProto()
        decoded.ParseFromString(response.content)
        return decoded
    except DecodeError as e:
        print(f"[!] DecodeError: {e}")
        return None
    except Exception as e:
        print(f"[!] Error in get_player_info: {e}")
        return None


async def execute_like_process(uid, region, requests_count=None):
    global api_used_count
    region = region.upper()
    batch_size = max(1, min(300, int(requests_count if requests_count is not None else like_batch_count)))
    tokens = load_tokens(region)
    if not tokens:
        target_file = os.path.basename(get_token_filepath(region))
        return {"error": f"Token file {target_file} is empty. Add JWT tokens first."}, 500

    token = tokens[0].get("token")
    if not token:
        return {"error": "Invalid token format in JSON file."}, 500

    encrypted_uid = enc_uid(uid)
    if encrypted_uid is None:
        return {"error": "UID encryption failed."}, 500

    before = await asyncio.to_thread(get_player_info, encrypted_uid, region, token)
    if before is None:
        return {"error": "Failed to fetch initial player info (check tokens or UID)."}, 500

    before_like = before.AccountInfo.Likes
    like_url = f"{get_base_url(region)}/LikeProfile"

    raw_responses = await send_multiple_likes(uid, region, like_url, max_requests=batch_size)
    http_200_count = sum(1 for r in raw_responses if isinstance(r, dict) and r.get("status") == 200)

    after = await asyncio.to_thread(get_player_info, encrypted_uid, region, token)
    if after is None:
        return {"error": "Failed to fetch final player info."}, 500

    after_like = after.AccountInfo.Likes
    like_given = after_like - before_like
    status = 1 if like_given > 0 else 2

    if status == 1:
        api_used_count += 1

    remaining = max(API_DAILY_LIMIT - api_used_count, 0)

    result = OrderedDict([
        ("LikesGivenByAPI", like_given),
        ("LikesafterCommand", after_like),
        ("LikesbeforeCommand", before_like),
        ("RequestsSent", batch_size),
        ("Http200Responses", http_200_count),
        ("PlayerNickname", after.AccountInfo.PlayerNickname),
        ("Level", after.AccountInfo.Levels),
        ("Region", after.AccountInfo.PlayerRegion),
        ("UID", after.AccountInfo.UID),
        ("status", status),
        ("daily_limit", API_DAILY_LIMIT),
        ("used", api_used_count),
        ("remaining", remaining),
        ("developer", DEVELOPER_USERNAME)
    ])
    return result, 200


flask_app = Flask(__name__)
flask_app.config["JSON_SORT_KEYS"] = False


@flask_app.route("/", methods=["GET"])
def home():
    accounts_count = len(load_accounts())
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TYNEX x OB56 | Unified API and Bot</title>
  <style>
    *{{box-sizing:border-box}}body{{margin:0;min-height:100vh;background:#080d18;color:#eaf3ff;
    font-family:Arial,Helvetica,sans-serif;display:grid;place-items:center;padding:24px}}
    main{{width:min(680px,100%);padding:32px;border:1px solid #16364b;border-radius:22px;
    background:linear-gradient(145deg,#101d30,#0a1220);box-shadow:0 18px 60px #0008}}
    .brand{{color:#28d9ff;font-size:13px;font-weight:800;letter-spacing:3px}}
    h1{{font-size:clamp(24px,6vw,36px);margin:12px 0 8px}}
    p{{color:#a9bdd0;line-height:1.65}}.status{{display:inline-flex;align-items:center;gap:9px;
    border:1px solid #17634f;background:#0b2a27;color:#72f2c3;border-radius:30px;
    padding:8px 13px;font-size:13px;font-weight:700;margin:12px 0 20px}}
    .dot{{width:8px;height:8px;border-radius:50%;background:#35e6a5}}
    .endpoint{{padding:15px 17px;background:#070d17;border:1px solid #1b3045;border-radius:12px;
    margin-top:12px;overflow-wrap:anywhere}}.method{{color:#35e6a5;font-weight:800;margin-right:10px}}
    code{{color:#d7efff}}.foot{{font-size:12px;color:#71869b;margin-top:25px}}
  </style>
</head>
<body><main>
  <div class="brand">TYNEX x OB56</div>
  <h1>UNIFIED LIKE API AND BOT</h1>
  <p>Running on Pydroid 3.</p>
  <div class="status"><span class="dot"></span> ONLINE | {accounts_count} ACCOUNTS LOADED | BATCH: {like_batch_count}</div>
  <div class="endpoint"><span class="method">GET</span><code>/like?uid=UID&amp;region=IND&amp;count={like_batch_count}</code></div>
  <div class="endpoint"><span class="method">GET</span><code>/like?uid=UID&amp;server_name=IND</code></div>
  <div class="endpoint"><span class="method">GET</span><code>/remain</code> | <code>/health</code></div>
  <p>Supported regions: <b>BD, IND, BR, US, NA, SAC</b>.</p>
  <div class="foot">DEV: {DEVELOPER_USERNAME}</div>
</main></body></html>"""


@flask_app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "service": "TYNEX x OB56 UNIFIED API",
        "loaded_accounts": len(load_accounts()),
        "like_batch_count": like_batch_count,
        "developer": DEVELOPER_USERNAME
    })


@flask_app.route("/remain", methods=["GET"])
def remain_info():
    remaining = max(API_DAILY_LIMIT - api_used_count, 0)
    return jsonify({
        "daily_limit": API_DAILY_LIMIT,
        "remaining": remaining,
        "used": api_used_count,
        "like_batch_count": like_batch_count,
        "loaded_accounts": len(load_accounts()),
        "developer": DEVELOPER_USERNAME
    })


@flask_app.route("/like", methods=["GET"])
def handle_like():
    uid = request.args.get("uid")
    region = (request.args.get("region") or request.args.get("server_name") or "").upper()
    api_key = request.args.get("key")
    count_param = request.args.get("count")

    if api_key is not None and api_key not in VALID_API_KEYS:
        result = OrderedDict([("error", "Invalid API key"), ("status", 3)])
        return flask_app.response_class(
            response=json.dumps(result, separators=(",", ":")),
            status=401,
            mimetype="application/json"
        )

    if not uid or not region:
        return jsonify({"error": "UID and region (or server_name) are required"}), 400

    custom_count = None
    if count_param and count_param.isdigit():
        custom_count = max(1, min(300, int(count_param)))

    try:
        result, status_code = asyncio.run(execute_like_process(uid, region, requests_count=custom_count))
        return flask_app.response_class(
            response=json.dumps(result, separators=(",", ":")),
            status=status_code,
            mimetype="application/json"
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def run_flask():
    flask_app.run(host="0.0.0.0", port=SERVER_PORT, debug=False, use_reloader=False)


def is_admin(uid):
    return uid in ADMIN_IDS


def today_str():
    return str(date.today())


def can_user_like(uid):
    if is_admin(uid):
        return True
    t = today_str()
    uid_str = str(uid)
    if uid_str not in user_limits or user_limits[uid_str]["date"] != t:
        user_limits[uid_str] = {"date": t, "count": 0}
        return True
    return user_limits[uid_str]["count"] < bot_daily_limit


def update_user_like(uid):
    if is_admin(uid):
        return
    t = today_str()
    uid_str = str(uid)
    if uid_str not in user_limits or user_limits[uid_str]["date"] != t:
        user_limits[uid_str] = {"date": t, "count": 0}
    user_limits[uid_str]["count"] += 1

    if t not in daily_stats:
        daily_stats[t] = {"total": 0, "users": {}}
    daily_stats[t]["total"] += 1
    if uid_str not in daily_stats[t]["users"]:
        daily_stats[t]["users"][uid_str] = 0
    daily_stats[t]["users"][uid_str] += 1
    save_all()


def is_group_allowed(chat_id, chat_type):
    if chat_type == "private":
        return True
    if bot_mode == "public":
        return True
    return str(chat_id) in allowed_groups


async def reset_midnight(context: ContextTypes.DEFAULT_TYPE):
    global user_limits, api_used_count
    user_limits = {}
    api_used_count = 0
    save_all()
    print(f"[{datetime.now()}] Daily limits reset")


async def block_non_admin_private(update: Update) -> bool:
    chat_type = update.effective_chat.type
    user_id = update.effective_user.id
    if chat_type == "private" and not is_admin(user_id):
        await update.message.reply_text(
            f"Bot works in groups only.\nAdmin: {DEVELOPER_USERNAME}",
            parse_mode="Markdown"
        )
        return True
    return False


async def reply(update: Update, text: str):
    await update.message.reply_text(text, parse_mode="Markdown")


def build_dev_keyboard():
    mode_btn = "Mode: PUBLIC" if bot_mode == "public" else "Mode: PRIVATE"
    status_btn = "Bot: ON" if bot_status == "on" else "Bot: OFF"
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(status_btn, callback_data="dev_toggle_status"),
            InlineKeyboardButton(mode_btn, callback_data="dev_toggle_mode"),
        ],
        [
            InlineKeyboardButton("Check Tokens", callback_data="dev_check_tokens"),
            InlineKeyboardButton("Stats Today", callback_data="dev_stats"),
        ],
        [
            InlineKeyboardButton("Batch -25", callback_data="dev_batch_sub"),
            InlineKeyboardButton("Batch +25", callback_data="dev_batch_add"),
        ],
    ])


def format_dev_panel_text():
    ind_list = load_tokens("IND") or []
    bd_list = load_tokens("BD") or []
    br_list = load_tokens("BR") or []
    valid_ind = sum(1 for item in ind_list if inspect_jwt_token(item.get("token", "")).get("expired") is False)
    return (
        f"*DEVELOPER CONTROL PANEL* ({DEVELOPER_USERNAME})\n"
        f"--------------------------\n"
        f"*Status:* `{bot_status.upper()}` | *Mode:* `{bot_mode.upper()}`\n"
        f"*Requests per Like Run:* `{like_batch_count}`\n"
        f"*User Daily Limit:* `{bot_daily_limit}` | *API Limit:* `{API_DAILY_LIMIT}`\n"
        f"*Tokens:* IND `{valid_ind}/{len(ind_list)} valid` | BD `{len(bd_list)}` | BR/US `{len(br_list)}`\n"
        f"*Accounts:* `{len(load_accounts())}` | *Allowed Groups:* `{len(allowed_groups)}`"
    )


async def dev_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    await update.message.reply_text(
        format_dev_panel_text(),
        parse_mode="Markdown",
        reply_markup=build_dev_keyboard()
    )


async def dev_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global bot_status, bot_mode, like_batch_count
    query = update.callback_query
    if not query:
        return
    if not is_admin(query.from_user.id):
        await query.answer("Admin only.", show_alert=True)
        return

    data = query.data
    if data == "dev_toggle_status":
        bot_status = "off" if bot_status == "on" else "on"
        save_all()
        await query.answer(f"Bot status: {bot_status.upper()}")
    elif data == "dev_toggle_mode":
        bot_mode = "private" if bot_mode == "public" else "public"
        save_all()
        await query.answer(f"Bot mode: {bot_mode.upper()}")
    elif data == "dev_batch_sub":
        like_batch_count = max(1, like_batch_count - 25)
        save_all()
        await query.answer(f"Batch set to {like_batch_count}")
    elif data == "dev_batch_add":
        like_batch_count = min(300, like_batch_count + 25)
        save_all()
        await query.answer(f"Batch set to {like_batch_count}")
    elif data == "dev_check_tokens":
        lines = ["*TOKEN CHECK REPORT*"]
        for reg in ["IND", "BD", "BR"]:
            tlist = load_tokens(reg) or []
            if not tlist:
                lines.append(f"`{reg}`: 0 tokens")
                continue
            ok_cnt = 0
            exp_cnt = 0
            for idx, item in enumerate(tlist, 1):
                info = inspect_jwt_token(item.get("token", ""))
                if info["expired"] is True:
                    exp_cnt += 1
                    lines.append(f"`{reg} #{idx}`: EXPIRED")
                elif info["expired"] is False:
                    ok_cnt += 1
                    lines.append(f"`{reg} #{idx}`: ACTIVE (reg={info['region']})")
                else:
                    lines.append(f"`{reg} #{idx}`: UNVERIFIED_FORMAT")
            lines.append(f"Summary `{reg}`: {ok_cnt} active / {exp_cnt} expired")
        await query.answer("Tokens checked.")
        await query.message.reply_text("\n".join(lines), parse_mode="Markdown")
        return
    elif data == "dev_stats":
        t = today_str()
        total = daily_stats.get(t, {}).get("total", 0)
        users_count = len(daily_stats.get(t, {}).get("users", {}))
        await query.answer("Stats loaded.")
        await query.message.reply_text(
            f"*TODAY STATS ({t})*\nLikes sent runs: `{total}`\nActive users: `{users_count}`\nAPI used: `{api_used_count}/{API_DAILY_LIMIT}`",
            parse_mode="Markdown"
        )
        return

    try:
        await query.edit_message_text(
            format_dev_panel_text(),
            parse_mode="Markdown",
            reply_markup=build_dev_keyboard()
        )
    except Exception:
        pass


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await block_non_admin_private(update):
        return
    if bot_status == "off" and not is_admin(update.effective_user.id):
        await reply(update, "Bot is currently OFF")
        return
    msg = (
        "*FREE FIRE LIKE BOT (OB56)*\n"
        "------------------------\n"
        "/like REGION UID [COUNT] - Send real likes\n"
        "/info - Check remaining limit & settings\n"
        "/accounts - Loaded accounts & tokens\n"
        "/help - Show all commands\n\n"
        "Example: `/like IND 14160011100`\n"
        f"Default batch requests: `{like_batch_count}`\n"
        f"Daily limit: `{bot_daily_limit}`\n"
        "Regions: `BD, IND, BR, US, NA, SAC`\n"
        f"Dev: {DEVELOPER_USERNAME}\n"
        "------------------------"
    )
    await reply(update, msg)


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await block_non_admin_private(update):
        return
    if bot_status == "off" and not is_admin(update.effective_user.id):
        await reply(update, "Bot is currently OFF")
        return
    msg = (
        "*COMMAND LIST*\n\n"
        "/like REGION UID [COUNT] - Send likes\n"
        "/info - Check remaining limit\n"
        "/accounts - Check loaded accounts and tokens\n\n"
        "*Developer & Admin Commands:*\n"
        "/dev - Open interactive developer control panel\n"
        "/checktokens [REGION] - Inspect token validity & expiry\n"
        "/setcount <1-300> - Control requests per like run\n"
        "/setlimit <num> - Daily limit per user\n"
        "/setapilimit <num> - Daily API limit\n"
        "/allow / /revoke - Allow or remove current group\n"
        "/off / /on - Turn bot off or on\n"
        "/stats - Today stats\n"
        "/setprivate / /setpublic - Group mode\n"
        "/addadmin <id> - Add admin ID\n"
        "/addtoken <REGION> <JWT_TOKEN> - Add token\n"
        "/cleartokens <REGION> - Clear region token file"
    )
    await reply(update, msg)


async def accounts_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await block_non_admin_private(update):
        return
    accs = load_accounts()
    bd_t = len(load_tokens("BD") or [])
    ind_t = len(load_tokens("IND") or [])
    br_t = len(load_tokens("BR") or [])
    await reply(
        update,
        f"*Loaded Accounts:* `{len(accs)}`\n"
        f"*Active Tokens:*\n"
        f"BD: `{bd_t}` | IND: `{ind_t}` | BR/US: `{br_t}`\n"
        f"*Batch Requests per Run:* `{like_batch_count}`"
    )


async def checktokens_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    regions = [context.args[0].upper()] if context.args else ["IND", "BD", "BR"]
    lines = ["*JWT TOKEN INSPECTION*"]
    for reg in regions:
        tlist = load_tokens(reg) or []
        lines.append(f"\n*Region {reg}* (`{len(tlist)}` tokens):")
        for i, item in enumerate(tlist, 1):
            tok = item.get("token", "")
            info = inspect_jwt_token(tok)
            if not info["valid_format"]:
                lines.append(f"  #{i}: non-JWT / opaque format")
            else:
                exp_str = "EXPIRED" if info["expired"] else "ACTIVE"
                lines.append(f"  #{i}: `{exp_str}` | reg=`{info['region']}` | exp=`{info['exp']}`")
    await reply(update, "\n".join(lines))


async def info_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await block_non_admin_private(update):
        return
    if bot_status == "off" and not is_admin(update.effective_user.id):
        await reply(update, "Bot is currently OFF")
        return
    uid = update.effective_user.id
    if is_admin(uid):
        await reply(
            update,
            f"*Admin Account* ({DEVELOPER_USERNAME})\n"
            f"*Unlimited likes*\n"
            f"*Batch requests per run:* `{like_batch_count}`\n"
            f"*Accounts:* `{len(load_accounts())}`"
        )
        return
    t = today_str()
    uid_str = str(uid)
    used = user_limits.get(uid_str, {}).get("count", 0) if uid_str in user_limits and user_limits[uid_str]["date"] == t else 0
    remaining = max(bot_daily_limit - used, 0)
    msg = (
        "*BOT INFO*\n\n"
        f"Mode: `{bot_mode.upper()}`\n"
        f"Status: `{bot_status.upper()}`\n"
        f"Batch requests: `{like_batch_count}`\n"
        f"Daily limit: `{bot_daily_limit}`\n"
        f"Used today: `{used}`\n"
        f"Remaining: `{remaining}`\n"
        f"Dev: {DEVELOPER_USERNAME}"
    )
    await reply(update, msg)


async def like_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await block_non_admin_private(update):
        return
    user_id = update.effective_user.id
    if bot_status == "off" and not is_admin(user_id):
        await reply(update, "Bot is currently OFF")
        return

    chat_id = update.effective_chat.id
    chat_type = update.effective_chat.type
    if chat_type != "private" and not is_group_allowed(chat_id, chat_type):
        await reply(update, "Bot works only in allowed groups.")
        return

    if len(context.args) not in (2, 3):
        await reply(update, "Usage: `/like REGION UID [COUNT]`\nExample: `/like IND 14160011100 100`")
        return

    region = context.args[0].upper()
    uid = context.args[1]
    if not uid.isdigit():
        await reply(update, "UID must contain digits only.")
        return

    custom_count = None
    if len(context.args) == 3:
        if not context.args[2].isdigit():
            await reply(update, "COUNT must be a number between 1 and 300.")
            return
        custom_count = max(1, min(300, int(context.args[2])))
        if not is_admin(user_id) and custom_count > like_batch_count:
            custom_count = like_batch_count

    if not can_user_like(user_id):
        used = user_limits.get(str(user_id), {}).get("count", 0)
        await reply(update, f"Daily limit reached: `{used}/{bot_daily_limit}`.")
        return

    active_batch = custom_count if custom_count is not None else like_batch_count
    proc_msg = await update.message.reply_text(
        f"Sending likes...\nUID: `{uid}`\nRegion: `{region}`\nRequests: `{active_batch}`",
        parse_mode="Markdown"
    )

    data, status_code = await execute_like_process(uid, region, requests_count=active_batch)

    if status_code != 200 or "error" in data:
        error_msg = data.get("error", "Unknown error")
        await proc_msg.edit_text(f"Error:\n{error_msg}", parse_mode="Markdown")
        return

    status = data.get("status")
    player = data.get("PlayerNickname", "Unknown")
    uid_resp = data.get("UID", uid)
    region_resp = data.get("Region", region)
    level = data.get("Level", "N/A")
    before = data.get("LikesbeforeCommand", 0)
    after = data.get("LikesafterCommand", 0)
    given = data.get("LikesGivenByAPI", 0)
    req_sent = data.get("RequestsSent", active_batch)
    http_ok = data.get("Http200Responses", 0)
    api_limit = data.get("daily_limit", API_DAILY_LIMIT)
    api_used = data.get("used", api_used_count)
    api_rem = data.get("remaining", API_DAILY_LIMIT)

    if status == 1:
        update_user_like(user_id)
        user_used = user_limits.get(str(user_id), {}).get("count", 0) if not is_admin(user_id) else "Unlimited"
        result = (
            f"*LIKES SENT*\n\n"
            f"Name: {player}\n"
            f"UID: `{uid_resp}`\n"
            f"Region: {region_resp}\n"
            f"Level: {level}\n\n"
            f"Likes given: `+{given}`\n"
            f"Total: `{before}` -> `{after}`\n"
            f"Requests / HTTP 200: `{req_sent}` / `{http_ok}`\n\n"
            f"Your usage: `{user_used}/{bot_daily_limit if not is_admin(user_id) else 'Unlimited'}`\n"
            f"Dev: {DEVELOPER_USERNAME}"
        )
    elif status == 2:
        result = (
            f"*NO LIKES ADDED (0 DELTA)*\n\n"
            f"Name: {player}\n"
            f"UID: `{uid_resp}`\n"
            f"Region: {region_resp}\n"
            f"Level: {level}\n\n"
            f"Likes sent: `0`\n"
            f"Total likes: `{before}`\n"
            f"Requests / HTTP 200: `{req_sent}` / `{http_ok}`\n\n"
            f"API limit: `{api_used}/{api_limit}` (Remaining: `{api_rem}`)"
        )
    else:
        result = f"Unknown status: {status}"

    await proc_msg.edit_text(result, parse_mode="Markdown")


async def allow_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    chat = update.effective_chat
    if chat.type == "private":
        await reply(update, "Use this command in a group.")
        return
    gid = str(chat.id)
    allowed_groups[gid] = {"name": chat.title, "by": update.effective_user.id, "date": today_str()}
    save_all()
    await reply(update, f"Group allowed: {chat.title}")


async def revoke_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    chat = update.effective_chat
    if chat.type == "private":
        await reply(update, "Use this command in a group.")
        return
    gid = str(chat.id)
    if gid in allowed_groups:
        del allowed_groups[gid]
        save_all()
        await reply(update, f"Group removed: {chat.title}")
    else:
        await reply(update, "Group was not in allowed list.")


async def off_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    global bot_status
    bot_status = "off"
    save_all()
    await reply(update, "Bot is now OFF")


async def on_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    global bot_status
    bot_status = "on"
    save_all()
    await reply(update, "Bot is now ON")


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    t = today_str()
    if t not in daily_stats:
        await reply(update, "No stats recorded for today.")
        return
    total = daily_stats[t]["total"]
    users_count = len(daily_stats[t]["users"])
    msg = (
        f"*TODAY STATS ({t})*\n\n"
        f"Total likes sent: `{total}`\n"
        f"Users: `{users_count}`\n"
        f"Batch requests: `{like_batch_count}`\n"
        f"Limit per user: `{bot_daily_limit}`\n"
        f"Mode: `{bot_mode.upper()}`\n"
        f"Loaded accounts: `{len(load_accounts())}`"
    )
    await reply(update, msg)


async def set_private(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    global bot_mode
    bot_mode = "private"
    save_all()
    await reply(update, "Bot mode set to PRIVATE")


async def set_public(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    global bot_mode
    bot_mode = "public"
    save_all()
    await reply(update, "Bot mode set to PUBLIC")


async def set_limit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 1 or not context.args[0].isdigit():
        await reply(update, "Usage: `/setlimit <number>`")
        return
    global bot_daily_limit
    bot_daily_limit = max(1, int(context.args[0]))
    save_all()
    await reply(update, f"Daily limit set to `{bot_daily_limit}`")


async def set_count_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 1 or not context.args[0].isdigit():
        await reply(update, "Usage: `/setcount <1-300>`")
        return
    global like_batch_count
    like_batch_count = max(1, min(300, int(context.args[0])))
    save_all()
    await reply(update, f"Requests per like run set to `{like_batch_count}`")


async def set_api_limit_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 1 or not context.args[0].isdigit():
        await reply(update, "Usage: `/setapilimit <number>`")
        return
    global API_DAILY_LIMIT
    API_DAILY_LIMIT = max(1, int(context.args[0]))
    save_all()
    await reply(update, f"Daily API limit set to `{API_DAILY_LIMIT}`")


async def add_admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 1 or not context.args[0].isdigit():
        await reply(update, "Usage: `/addadmin <USER_ID>`")
        return
    new_admin = int(context.args[0])
    if new_admin not in ADMIN_IDS:
        ADMIN_IDS.append(new_admin)
        save_all()
    await reply(update, f"Admin added: `{new_admin}`")


async def add_token_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 2:
        await reply(update, "Usage: `/addtoken <REGION> <JWT_TOKEN>`")
        return
    region = context.args[0].upper()
    new_token = context.args[1].strip()
    filepath = get_token_filepath(region)

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            tokens = json.load(f)
            if not isinstance(tokens, list):
                tokens = []
    except Exception:
        tokens = []

    tokens.append({"token": new_token})
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(tokens, f, indent=2)

    await reply(update, f"Token saved to `{os.path.basename(filepath)}` (Total: `{len(tokens)}`)")


async def clear_tokens_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await reply(update, "Admin only command.")
        return
    if len(context.args) != 1:
        await reply(update, "Usage: `/cleartokens <REGION>`")
        return
    region = context.args[0].upper()
    filepath = get_token_filepath(region)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump([], f, indent=2)
    await reply(update, f"Cleared `{os.path.basename(filepath)}`.")


def main():
    load_data()
    print(f"Loaded accounts: {len(load_accounts())}")
    print(f"Admins: {ADMIN_IDS} ({DEVELOPER_USERNAME})")

    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    print(f"Flask API running on http://127.0.0.1:{SERVER_PORT}")

    request = HTTPXRequest(connect_timeout=30.0, read_timeout=30.0)
    tg_app = Application.builder().token(BOT_TOKEN).request(request).build()

    if tg_app.job_queue:
        tg_app.job_queue.run_daily(reset_midnight, time=dt_time(hour=0, minute=0, second=0), days=tuple(range(7)))

    tg_app.add_handler(CommandHandler("start", start_cmd))
    tg_app.add_handler(CommandHandler("help", help_cmd))
    tg_app.add_handler(CommandHandler("info", info_cmd))
    tg_app.add_handler(CommandHandler("accounts", accounts_cmd))
    tg_app.add_handler(CommandHandler("like", like_cmd))
    tg_app.add_handler(CommandHandler("dev", dev_cmd))
    tg_app.add_handler(CommandHandler("checktokens", checktokens_cmd))
    tg_app.add_handler(CommandHandler("allow", allow_group))
    tg_app.add_handler(CommandHandler("revoke", revoke_group))
    tg_app.add_handler(CommandHandler("off", off_cmd))
    tg_app.add_handler(CommandHandler("on", on_cmd))
    tg_app.add_handler(CommandHandler("stats", stats_cmd))
    tg_app.add_handler(CommandHandler("setprivate", set_private))
    tg_app.add_handler(CommandHandler("setpublic", set_public))
    tg_app.add_handler(CommandHandler("setlimit", set_limit))
    tg_app.add_handler(CommandHandler("setcount", set_count_cmd))
    tg_app.add_handler(CommandHandler("setapilimit", set_api_limit_cmd))
    tg_app.add_handler(CommandHandler("addadmin", add_admin_cmd))
    tg_app.add_handler(CommandHandler("addtoken", add_token_cmd))
    tg_app.add_handler(CommandHandler("cleartokens", clear_tokens_cmd))
    tg_app.add_handler(CallbackQueryHandler(dev_callback, pattern="^dev_"))

    print("Telegram bot is running...")
    tg_app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
