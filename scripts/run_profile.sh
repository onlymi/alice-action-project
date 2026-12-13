# 프로젝트의 로컬 실험 설정으로 Python 모듈을 실행합니다.
run_profile() {
    module=$1
    profile=$2
    shift 2

    case "$profile" in
        default) config=experiment.local.json ;;
        combined|data1|data2) config="experiment.$profile.local.json" ;;
        *) echo "알 수 없는 프로필입니다. default, combined, data1, data2 중에서 선택하세요." >&2; exit 2 ;;
    esac

    if [ ! -f "$root/$config" ]; then
        echo "설정 파일이 없습니다. $config 파일을 확인하세요." >&2
        exit 2
    fi

    ALICE_EXPERIMENT_CONFIG="$root/$config" PYTHONPATH="$root/src" \
        exec "$root/.venv/bin/python" -m "$module" "$@"
}
